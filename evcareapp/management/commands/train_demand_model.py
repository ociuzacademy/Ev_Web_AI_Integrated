"""Train the charging demand prediction model.

Usage:
  python manage.py train_demand_model

Reads every past time slot from the database, builds the features, checks the
accuracy on the most recent 4 weeks, then trains the final model on all data
and saves it to evcareapp/ai/trained/demand_model.joblib.

Run it again whenever you want the model to learn from new bookings (for
example once a week, or from the admin "AI Demand Model" page).
"""
from django.core.management.base import BaseCommand, CommandError

from evcareapp.ai import model as demand_model


class Command(BaseCommand):
    help = 'Train the AI charging demand prediction model from booking history.'

    def handle(self, *args, **opts):
        try:
            bundle = demand_model.train(verbose=self.stdout.write)
        except ValueError as exc:
            raise CommandError(str(exc))
        top = ', '.join(f"{i['label']} ({i['percent']}%)" for i in bundle['importance'][:3])
        if top:
            self.stdout.write(f'Most important signals: {top}')
        self.stdout.write(self.style.SUCCESS('Demand model trained successfully.'))
