"""Training, saving and loading the charging demand model."""
import os
import threading
from datetime import date, datetime

import joblib
import numpy as np
from django.conf import settings
from django.utils import timezone

from .features import FEATURES, FEATURE_LABELS, build_training_frame, load_slot_history

MIN_ROWS = 500          # below this there is not enough history to learn from
TEST_DAYS = 28          # most recent days held out to measure accuracy
MODEL_VERSION = 1

_cache = {'mtime': None, 'bundle': None}
_lock = threading.Lock()


def model_path():
    return settings.DEMAND_MODEL_PATH


def _new_model():
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(
        max_iter=300,
        learning_rate=0.06,
        max_leaf_nodes=31,
        min_samples_leaf=40,
        l2_regularization=1.0,
        early_stopping=True,
        validation_fraction=0.1,
        n_iter_no_change=20,
        random_state=42,
    )


def _evaluate(model, X_test, y_test, frame_test):
    from sklearn.metrics import accuracy_score, brier_score_loss, roc_auc_score

    proba = model.predict_proba(X_test)[:, 1]
    metrics = {
        'test_rows': int(len(y_test)),
        'accuracy': float(accuracy_score(y_test, proba >= 0.5)),
        'brier': float(brier_score_loss(y_test, proba)),
    }
    if len(np.unique(y_test)) > 1:
        metrics['auc'] = float(roc_auc_score(y_test, proba))
        # Baseline: "same as this slot's recent history" without the model.
        metrics['baseline_auc'] = float(roc_auc_score(y_test, frame_test['slot_rate_8w']))
    # Error on the number of bookings per station per day.
    daily = frame_test.assign(pred=proba).groupby(['station_id', 'date']).agg(
        actual=('booked', 'sum'), pred=('pred', 'sum'))
    metrics['daily_bookings_mae'] = float((daily['actual'] - daily['pred']).abs().mean())
    metrics['avg_daily_bookings'] = float(daily['actual'].mean())
    return metrics


def _importance(model, X_test, y_test):
    from sklearn.inspection import permutation_importance

    n = min(len(X_test), 4000)
    rng = np.random.RandomState(0)
    idx = rng.choice(len(X_test), n, replace=False)
    result = permutation_importance(model, X_test.iloc[idx], y_test.iloc[idx],
                                    scoring='roc_auc', n_repeats=3, random_state=0)
    items = [
        {'feature': f, 'label': FEATURE_LABELS.get(f, f), 'score': float(max(s, 0.0))}
        for f, s in zip(FEATURES, result.importances_mean)
    ]
    total = sum(i['score'] for i in items) or 1.0
    for i in items:
        i['percent'] = round(100 * i['score'] / total, 1)
    return sorted(items, key=lambda i: i['score'], reverse=True)


def train(verbose=print):
    """Train on all past slots in the database and save the model file."""
    history = load_slot_history(until=timezone.localdate())
    if len(history) < MIN_ROWS:
        raise ValueError(
            f'Only {len(history)} past time slots found; at least {MIN_ROWS} are needed. '
            'Run "python manage.py generate_demand_history" to create demo history first.'
        )

    verbose(f'Loaded {len(history):,} past time slots '
            f'({history["date"].min().date()} to {history["date"].max().date()}).')
    frame, prior = build_training_frame(history)

    # Time-based split: train on older days, test on the most recent days.
    cutoff = frame['date'].max() - np.timedelta64(TEST_DAYS - 1, 'D')
    train_part = frame[frame['date'] < cutoff]
    test_part = frame[frame['date'] >= cutoff]

    metrics, importance = {}, []
    if len(train_part) >= MIN_ROWS and len(test_part) > 0 and train_part['booked'].nunique() > 1:
        model = _new_model().fit(train_part[FEATURES], train_part['booked'])
        metrics = _evaluate(model, test_part[FEATURES], test_part['booked'], test_part)
        importance = _importance(model, test_part[FEATURES], test_part['booked'])
        verbose('Test on the last %d days: accuracy %.1f%%, AUC %s (history-only baseline %s), '
                'error %.2f bookings per station per day.' % (
                    TEST_DAYS, metrics['accuracy'] * 100,
                    '%.3f' % metrics['auc'] if 'auc' in metrics else 'n/a',
                    '%.3f' % metrics['baseline_auc'] if 'baseline_auc' in metrics else 'n/a',
                    metrics['daily_bookings_mae']))

    if frame['booked'].nunique() < 2:
        raise ValueError('History has only booked or only free slots; the model cannot learn from that.')

    # Final model uses all the data.
    model = _new_model().fit(frame[FEATURES], frame['booked'])

    bundle = {
        'version': MODEL_VERSION,
        'model': model,
        'features': FEATURES,
        'prior': prior,
        'trained_at': datetime.now().isoformat(timespec='seconds'),
        'rows': int(len(frame)),
        'stations': int(frame['station_id'].nunique()),
        'date_from': str(frame['date'].min().date()),
        'date_to': str(frame['date'].max().date()),
        'booking_rate': float(frame['booked'].mean()),
        'metrics': metrics,
        'importance': importance,
    }
    path = model_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    joblib.dump(bundle, tmp)
    os.replace(tmp, path)
    _cache['mtime'] = None  # force reload
    verbose(f'Model saved to {path}')
    return bundle


def load():
    """Return the saved model bundle, or None if no model has been trained."""
    path = model_path()
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        return None
    with _lock:
        if _cache['mtime'] != mtime:
            try:
                bundle = joblib.load(path)
            except Exception:
                return None
            if bundle.get('version') != MODEL_VERSION:
                return None
            _cache['bundle'], _cache['mtime'] = bundle, mtime
        return _cache['bundle']


def model_info():
    """Model metadata without the model object (safe to show on a page)."""
    bundle = load()
    if not bundle:
        return None
    return {k: v for k, v in bundle.items() if k != 'model'}
