import unittest
from unittest.mock import patch

from scripts.fetch_jobs import fetch_lever_boards, lever_pay
from scripts.match_and_rank import match


class TestSources(unittest.TestCase):
    def test_salary_units(self):
        for interval, currency in [('per-hour-wage', 'USD'), ('per-year-salary', 'CAD')]:
            salary = dict(min=160000, max=215000, interval=interval, currency=currency)
            self.assertEqual(lever_pay({'salaryRange': salary}), '')

    @patch('scripts.fetch_jobs.requests.get')
    def test_lever_match(self, get):
        get.return_value.json.return_value = [{
            'categories': {'location': 'United States'}, 'workplaceType': 'remote',
            'text': 'Cloud Engineering Manager', 'hostedUrl': 'https://example.org/job',
            'salaryRange': dict(min=165000, max=210000, currency='USD', interval='per-year-salary'),
            'lists': [{'content': '<li>AWS and Terraform</li>'}],
        }]
        job, = fetch_lever_boards([dict(name='Example', token='example')])
        result = match(job, dict(skills=['AWS', 'Terraform'], salary_target=200000))
        self.assertEqual(result['region'], 'US remote')
        self.assertEqual(result['high'], 210000)
