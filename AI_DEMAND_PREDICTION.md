# EVCARE: AI Charging Demand Prediction + Bug Fixes

This update adds an AI module that predicts how busy every charging time slot
will be, and fixes the bugs and security problems found in the existing code.
The existing page designs are unchanged (see "Template changes" below).

---

## 1. Quick start

```bash
# 1. Install packages (scikit-learn, pandas, joblib are already in requirements.txt)
pip install -r requirements.txt

# 2. Database: MySQL as before (database "db_ev").
#    No new tables or columns, so no new migrations are needed.
python manage.py migrate

# 3. Create past booking history for training (demo data, see section 4)
python manage.py generate_demand_history --days 180

# 4. Train the AI model (about 10-20 seconds)
python manage.py train_demand_model

# 5. Run
python manage.py runserver
```

To run without MySQL (for a quick demo), set `EVCARE_DB=sqlite` first:

```bash
# Windows (cmd):   set EVCARE_DB=sqlite
# Windows (PS):    $env:EVCARE_DB="sqlite"
# Linux/macOS:     export EVCARE_DB=sqlite
python manage.py migrate
```

Run the automated tests (20 tests: fixes + AI):

```bash
set EVCARE_DB=sqlite
python manage.py test evcareapp
```

**Logins:** existing accounts keep their passwords (for example
`admin@gmail.com` / `123`). The first login turns the plain-text password into
a secure hash automatically.

---

## 2. Where to find the AI features

| Who | Menu | URL | What it shows |
|---|---|---|---|
| EV Station | Booking → **Demand Forecast (AI)** | `/station_demand_forecast/` | Next 3/7/14 days: expected bookings and revenue, peak and quiet hours, a day-by-day table, a demand heatmap (time × day), high-demand slots not opened yet, and pricing/maintenance advice |
| User | More → **Best Time to Charge (AI)** | `/user_best_time_to_charge/` | For a station, date and charger: the 3 least busy *available* slots with a Book button, busiest times to avoid, predicted demand for each time |
| Admin | Resources → **AI Demand Model** | `/admin_demand_model/` | Data size, model accuracy, AUC against a baseline, average error per day, which signals matter most, and a **Retrain** button |

If no model has been trained yet, the pages still work. They use a simple
statistical estimate and show a notice.

---

## 3. How the AI works

**Problem:** for every (station, charger type, date, time slot), predict the
probability that the slot gets booked.

**Model:** `HistGradientBoostingClassifier` (gradient-boosted decision trees)
from scikit-learn. It is fast, handles mixed features and works well on
tabular data.

**Features** (`evcareapp/ai/features.py`):

| Group | Features |
|---|---|
| Calendar | slot start time (plus sin/cos so 23:30 is close to 00:00), day of week, weekend, month, Indian national holiday |
| Charger | fast/slow (from the name: "fast", "DC", "CCS", "CHAdeMO"…), price, price relative to the station's other chargers |
| History | station booking rate (last 28 days); booking rate of this exact slot (last 8 weeks); same slot on the same weekday (last 12 weeks); booked at the same time last week |

The history features only use dates **before** the slot being predicted, so
the model never sees the answer while training. Rates are smoothed so a slot
with little history falls back to the overall average.

**Training** (`evcareapp/ai/model.py`):
1. Load all past time slots (`tbl_station_timeslot`, booked = 1, unbooked = 0).
2. Hold out the most recent 28 days as a test set (time-based split, like real use).
3. Report accuracy, ROC-AUC, Brier score and the error in bookings per station
   per day, and compare against a baseline that just uses the slot's recent history.
4. Measure which signals matter most (permutation importance).
5. Retrain on all data and save to `evcareapp/ai/trained/demand_model.joblib`.

**Forecasting** (`evcareapp/ai/forecast.py`): builds the same features for
future dates (history up to today), runs the model, then merges in the real
status of slots the station has already opened (booked/free).

**Results on your database plus 180 days of generated history:**
accuracy 75%, AUC 0.81 (baseline 0.78), error of about ±9 bookings per station
per day on a typical day of about 55. The model correctly learns the evening
peak (18:00–19:30), the morning peak and the different weekend pattern.

**Retraining:** run `python manage.py train_demand_model`, or press
**Retrain** on the admin page, for example once a week so it learns from new
bookings.

---

## 4. Demo history (`generate_demand_history`)

A new project has almost no bookings, which is not enough to train on. This
command fills the past N days with realistic slots and bookings for the
approved stations: weekday morning and evening peaks, a weekend midday peak,
busier fast chargers, station popularity, growth over time, seasons, holidays
and random busy or quiet days.

```bash
python manage.py generate_demand_history              # 180 days, all approved stations
python manage.py generate_demand_history --days 365
python manage.py generate_demand_history --stations 1 4
python manage.py generate_demand_history --clear      # remove the demo data again
```

* Existing (real) slots are never changed.
* Demo bookings belong to demo users `userN@demo.evcare` (password `demo123`).
* If there are no approved stations, 3 demo stations are created
  (`station1@demo.evcare` … password `demo123`).
* Monthly booking totals (`MonthlyBooking`) are recalculated.

In real use, skip this step once the system has a few months of real bookings.

---

## 5. Bugs and security issues fixed

### Security
| Problem | Fix |
|---|---|
| Passwords stored in plain text | Hashed with Django's PBKDF2 hasher. Old passwords still work and are upgraded at the next login. Profile forms show `********` instead of the password |
| Any page could be opened without logging in, and a user with id 1 could open station pages as station 1 | Login stores the role; new `RoleAccessMiddleware` blocks pages of other roles |
| Hard-coded admin login (`admin@gmail.com` / `123` in code) | Removed; the admin account in the database is used |
| Full card numbers and CVVs saved in the database | Only the last 4 digits are kept; CVV is never stored |
| Stations, service centres and users could edit or delete other accounts' records by changing the ID in the URL | Ownership checks on charger types, bookings, service types, products, partnership requests, investments, delete station, delivery profile, cart |
| Secret key and DB password only in code | Can now come from environment variables (`DJANGO_SECRET_KEY`, `DB_PASSWORD`, …); the old values remain as defaults |

### Data loss
| Problem | Fix |
|---|---|
| **Saving any time slot deleted every slot older than yesterday, and through CASCADE every past booking** (all revenue/booking history was being wiped) | Removed; history is kept |
| `create_time_slots_script.py` deleted all time slots, which also deleted all bookings | Now refuses to run when station slots exist |

### Crashes
| Problem | Fix |
|---|---|
| Log Out crashed (`logout()` called itself forever) | Uses `session.flush()` |
| Cart page crashed on Linux (`User/user_home.html`, wrong letter case) | `user/user_home.html` |
| Investment updates were never saved (`save()` only worked for new rows) | Fixed |
| `update_current_year_investments` used a field that does not exist | Uses `estimated_balance` |
| Station costs crashed when "other expenses" was empty | Treated as 0 |
| Admin "allot work" page: invalid `select_related` fields | Fixed field names |
| Station list and closest-orders crashed on a missing or invalid location | Handled ("N/A") |
| Admin approve/reject crashed without `?id=` | Handled |
| `delivery_status` crashed when an order was allotted twice | Fixed |

### Wrong behaviour
| Problem | Fix |
|---|---|
| Station list sorted by distance *text* ("10 km" before "2 km") | Sorted by the real number |
| Users could never cancel a booking (only "pending" allowed, but bookings are saved as "paid") | Paid bookings can be cancelled |
| Stations could never reject a booking (same reason) | Fixed |
| Approving a multi-slot booking approved only one slot | Groups by `booking_id` |
| Two users could book the same slot at the same moment, or book slots of another station | Slots are locked in a transaction and validated |
| Re-adding time slots reset already **booked** slots to free | Booked slots are left alone |
| "Total Bookings" statistics mixed all stations together | Only the logged-in station |
| Station saw every station's partnership requests and investments | Only its own |
| Service centre saw every order in the system | Only orders for its products |
| Admin "approved services" list was always empty (`'Approved'` vs `'approved'`) | Case-insensitive |
| Rejection and investment notifications never reached the user or station (an object was saved instead of an ID) | Saves the ID |
| Service centre registration allowed an email already used by another role | Checked across all roles |
| Delivery boy location from the form was ignored (always "0,0") | Saved |
| Orders already allotted to another delivery boy were listed again | Only unallotted paid orders |
| Delivery "undelivered" count was always 0 (`'pending'` vs `'Pending'`) | Fixed |
| Investor "stocks" page always said "not found" (read a different table than stations write to) | Reads the station's data |
| Investments were marked "paid" before payment | Marked paid after payment |
| Pending bookings showed the wrong user name | Fixed |
| Stocks form appeared empty right after saving | Fixed |
| Time zone was UTC | `Asia/Kolkata`, so "today" and forecasts match local time |

---

## 6. Files

**New**
```
evcareapp/ai/__init__.py
evcareapp/ai/features.py          feature engineering
evcareapp/ai/model.py             training, evaluation, save/load
evcareapp/ai/forecast.py          forecasts and summaries for pages
evcareapp/ai/trained/             saved model (demand_model.joblib)
evcareapp/views_ai.py             the 3 AI pages
evcareapp/auth_utils.py           password hashing and card masking
evcareapp/middleware.py           role-based page protection
evcareapp/management/commands/generate_demand_history.py
evcareapp/management/commands/train_demand_model.py
evcareapp/templates/station/station_demand_forecast.html
evcareapp/templates/user/user_best_time_to_charge.html
evcareapp/templates/admin/admin_demand_model.html
AI_DEMAND_PREDICTION.md           this file
```

**Changed:** `evcare/settings.py`, `evcareapp/views.py`, `evcareapp/models.py`
(behaviour only, no schema change), `evcareapp/urls.py`, `evcareapp/tests.py`,
`create_time_slots_script.py`.

### Template changes
Existing pages keep their design. The only edits to existing templates are:
* one menu link each in `station/station_home.html`, `user/user_home.html` and
  `admin/admin_home.html`, so the new pages can be reached;
* `user/user_cartpage.html`: first line `User/` → `user/` (the crash fix above).

The three new pages extend the existing home templates, so they use the same
header, menu, footer and colours.
