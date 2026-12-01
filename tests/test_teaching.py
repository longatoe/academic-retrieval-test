import importlib.util
import tempfile
import unittest
from datetime import date
from pathlib import Path

module_path = Path(__file__).resolve().parents[1]/'scripts/teaching.py'
spec = importlib.util.spec_from_file_location('refresh_teaching', module_path)
refresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refresh)

class TeachingRefreshTests(unittest.TestCase):
    def setUp(self):
        self.course = {'id':'13945','year':2025,'family':'statistics','title':'Metodi statistici per la bioingegneria (B)','subtitle':'Master’s degree in Bioengineering'}
        self.config = {'academicYearStartsMonth':9,'keepAcademicYears':2}
    def test_parse_nested_moodle_links_and_ignore_offsite(self):
        html = '''<h3><a href="/course/view.php?id=17222"><span>METODI <mark>STATISTICI</mark> PER LA BIOINGEGNERIA 2026-2027 - INP9087105 B</span></a></h3>
        <a href="https://evil.example/course/view.php?id=42">Untrusted</a><a href="/login/index.php">Login</a>'''
        courses = refresh.parse_courses(html)
        self.assertEqual(list(courses), ['17222'])
        self.assertEqual(refresh.describe('17222',courses['17222'])['title'],'Metodi statistici per la bioingegneria (B)')
    def test_two_year_window_rolls_in_september(self):
        courses = [self.course,{**self.course,'id':'17222','year':2026}]
        before = refresh.select_courses(courses,None,{},self.config,date(2027,8,31))
        after = refresh.select_courses(courses,None,{},self.config,date(2027,9,1))
        self.assertEqual(len(before),2)
        self.assertEqual([c['year'] for c in after],[2026])
    def test_visible_co_taught_course_survives_profile_omission(self):
        selected = refresh.select_courses([self.course],{}, {'statistics':{'13945':'Course'}},self.config,date(2026,12,1))
        self.assertEqual(len(selected),1)
    def test_unavailable_course_is_removed_from_complete_catalogue(self):
        selected = refresh.select_courses([self.course],{}, {'statistics':{}},self.config,date(2026,12,1))
        self.assertEqual(selected,[])
    def test_failed_source_retains_last_known_available_course(self):
        self.assertEqual(len(refresh.select_courses([self.course],None,{},self.config,date(2026,12,1))),1)
    def test_catalogue_alone_cannot_assign_somebody_elses_course(self):
        selected = refresh.select_courses([],{}, {'statistics':{'17451':'Metodi statistici A 2026-2027'}},self.config,date(2026,12,1))
        self.assertEqual(selected,[])
    def test_new_course_on_own_profile_is_discovered(self):
        selected = refresh.select_courses([],{'17058':'ELABORAZIONE DI SEGNALI BIOLOGICI 2026-2027 - INL1001851'}, {},self.config,date(2026,12,1))
        self.assertEqual(selected[0]['id'],'17058')
    def test_short_years_and_invalid_years(self):
        self.assertEqual(refresh.title_year('Healthcare data management and analytics 26/27'),2026)
        self.assertIsNone(refresh.title_year('Course 2026-2028'))
    def test_render_escapes_text_and_changes_only_teaching(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'index.html'
            path.write_text('BEFORE'+refresh.START+'old'+refresh.END+'AFTER',encoding='utf-8')
            refresh.update_page(path,[{**self.course,'title':'Data <script> & models'}])
            result = path.read_text(encoding='utf-8')
            self.assertTrue(result.startswith('BEFORE'+refresh.START))
            self.assertTrue(result.endswith(refresh.END+'AFTER'))
            self.assertIn('Data &lt;script&gt; &amp; models',result)
            self.assertNotIn('old',result)

if __name__ == '__main__':
    unittest.main()
