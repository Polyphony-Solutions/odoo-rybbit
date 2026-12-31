import ast
import unittest
from pathlib import Path
from xml.etree import ElementTree


class DashboardPanels(unittest.TestCase):
    def test_embedded_panels_filter_the_same_events_as_their_reports(self):
        path = Path(__file__).resolve().parents[1] / 'addons/website_rybbit_dashboard/views/dashboard.xml'
        views = ElementTree.parse(path)
        for report in ('report_traffic', 'report_conversions', 'report_content'):
            with self.subTest(report=report):
                action = views.find(f".//record[@id='{report}']/field[@name='domain']")
                panel = views.find(f".//board/column/action[@name='%({report})d']")
                self.assertEqual(ast.literal_eval(panel.attrib['domain']), ast.literal_eval(action.text))
