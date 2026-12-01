import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1]/'scripts/retrieve.py'
spec = importlib.util.spec_from_file_location('retrieve',path)
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
CONFIG = {'name':'Enrico Longato','scholarId':'qx7rjVoAAAAJ'}
PROFILE = '''<div id="gsc_prf_in">Enrico Longato</div>
<table id="gsc_rsb_st"><tr><td>Citations</td><td>2,060</td><td>1900</td></tr>
<tr><td>h-index</td><td>18</td><td>17</td></tr></table>
<table><tr class="gsc_a_tr"><td><a class="gsc_a_at" href="/citations?citation_for_view=qx7rjVoAAAAJ:paper">Title &amp; study</a>
<div class="gs_gray">E Longato, A Author</div><div class="gs_gray">Journal 12, 3</div></td>
<td><a class="gsc_a_ac">123</a></td><td class="gsc_a_y"><span>2025</span></td></tr></table>
<button id="gsc_bpf_more" disabled>Show more</button>'''

class RetrievalTests(unittest.TestCase):
    def test_scholar_uses_all_time_column_and_preserves_record_id(self):
        data = r.parse_scholar(PROFILE,CONFIG)
        self.assertEqual(data['metrics'],{'citations':2060,'h_index':18})
        self.assertEqual(data['records'][0]['scholar_id'],'paper')
        self.assertEqual(data['records'][0]['title'],'Title & study')
        self.assertEqual(data['records'][0]['citations'],123)
        self.assertEqual(data['records'][0]['year'],2025)
        self.assertFalse(data['has_more'])
    def test_scholar_detects_incomplete_pagination(self):
        self.assertTrue(r.parse_scholar(PROFILE.replace(' disabled',''),CONFIG)['has_more'])
    def test_scholar_rejects_different_author(self):
        with self.assertRaises(ValueError):
            r.parse_scholar(PROFILE.replace('>Enrico Longato<','>Other Person<'),CONFIG)
    def test_scholar_rejects_missing_metric_instead_of_zeroing_it(self):
        with self.assertRaises(ValueError):
            r.parse_scholar(PROFILE.replace('h-index','i10-index'),CONFIG)
    def test_scholar_rejects_challenge_or_empty_result(self):
        for html in ['<title>Just a moment...</title>',PROFILE.replace('gsc_a_tr','not-a-record')]:
            with self.assertRaises(ValueError):
                r.parse_scholar(html,CONFIG)
    def test_challenges_are_identified(self):
        self.assertTrue(r.challenge('<title>Just a moment...</title>'))
        self.assertTrue(r.challenge('<div>Verify you are human</div>'))
        self.assertFalse(r.challenge(PROFILE))
    def test_scopus_requires_complete_labelled_metrics_on_correct_profile(self):
        text = 'Enrico Longato\nCitations\n1,376\nDocuments\n65\nh-index\n16'
        self.assertEqual(r.parse_scopus(text,'Enrico Longato'),{'citations':1376,'documents':65,'h_index':16})
        with self.assertRaises(ValueError):
            r.parse_scopus(text.replace('Enrico Longato','Other Author'),'Enrico Longato')
        with self.assertRaises(ValueError):
            r.parse_scopus(text.replace('Documents\n65',''),'Enrico Longato')
    def test_quartiles_are_historical_and_best_across_categories(self):
        table = '''<table><tr><td>Medicine</td><td>2024</td><td>Q2</td></tr>
        <tr><td>Bioengineering</td><td>2024</td><td>Q1</td></tr>
        <tr><td>Medicine</td><td>2023</td><td>Q3</td></tr></table>'''
        years = r.parse_scimago(table)
        self.assertEqual(years['2024'],{'q':1,'category':'Bioengineering'})
        self.assertEqual(years['2023']['q'],3)
        with self.assertRaises(ValueError):
            r.parse_scimago('<title>Just a moment...</title>')
    def test_authentication_redirect_query_is_not_logged(self):
        self.assertEqual(r.safe_url('https://id.elsevier.com/auth?state=secret&code=secret'),'https://id.elsevier.com/auth')

if __name__ == '__main__':
    unittest.main()
