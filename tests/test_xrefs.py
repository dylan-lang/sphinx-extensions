"""Regression tests for Dylan role lookup. Run with python tests/test_xrefs.py."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

from docutils import nodes
from sphinx.addnodes import pending_xref

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'sphinxcontrib'))
from dylan.domain.dylandomain import DylanDomain


class CrossReferenceTests(unittest.TestCase):
    def setUp(self):
        self.domain = DylanDomain(SimpleNamespace(domaindata={}))
        self.add_object('print', 'library')
        self.add_object('print:print', 'module')
        self.add_object('print:print:print', 'function')

    def add_object(self, fullid, kind):
        name = fullid.split(':')[-1]
        self.domain.data['objects'][fullid] = ('index', kind, fullid, name, name, kind)
        self.domain.data['fullids'].setdefault(name, []).append(fullid)

    def resolve(self, role, target, library=None, module=None):
        node = pending_xref()
        node.dylan_curlibrary = library
        node.dylan_curmodule = module
        link = self.domain.resolve_xref(self.domain.env, 'index', None, role, target,
                                        node, nodes.literal('', target))
        return link['refid'] if link is not None else None

    def test_same_name_in_current_module(self):
        self.assertEqual(self.resolve('lib', 'print', 'Print', 'Print'), 'print')
        self.assertEqual(self.resolve('mod', 'print', 'Print', 'Print'), 'print:print')
        self.assertEqual(self.resolve('func', 'print', 'Print', 'Print'), 'print:print:print')

    def test_unique_short_names_without_context(self):
        self.assertEqual(self.resolve('mod', 'print'), 'print:print')
        self.assertEqual(self.resolve('func', 'print'), 'print:print:print')

    def test_qualified_names(self):
        self.assertEqual(self.resolve('mod', 'print:print'), 'print:print')
        self.assertEqual(self.resolve('func', 'print:print', 'Print'), 'print:print:print')
        self.assertEqual(self.resolve('func', 'print:print:print'), 'print:print:print')

    def test_ambiguous_module_needs_a_library(self):
        self.add_object('other:print', 'module')
        self.assertIsNone(self.resolve('mod', 'print'))
        self.assertEqual(self.resolve('mod', 'print', 'Other'), 'other:print')
        self.assertEqual(self.resolve('mod', 'print:print', 'Other'), 'print:print')

    def test_missing_module_does_not_link_to_a_function(self):
        self.add_object('print:print:write', 'function')
        self.assertIsNone(self.resolve('mod', 'write', 'print', 'print'))
        self.assertIsNone(self.resolve('mod', 'write'))


if __name__ == '__main__':
    unittest.main()
