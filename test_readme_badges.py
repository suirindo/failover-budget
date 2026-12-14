import re
import unittest
from pathlib import Path


class TestReadmeBadges(unittest.TestCase):
    """Badge markdown must point at image endpoints, not repository pages.

    GitHub itself does not serve a social or last-commit badge image from the
    repository URL. Those URLs return HTML, so GitHub renders the alt text
    instead of a badge. The shields.io GitHub endpoints return real SVG.
    """

    def test_all_readme_badges_point_at_image_endpoints(self):
        text = Path('README.md').read_text(encoding='utf-8')
        badges = re.findall(r'!\[([^\]]*)\]\(([^)\s]+)\)', text)
        self.assertTrue(badges, 'README.md has no image badges')
        non_shields = {
            'https://github.com/rahmankhanjohn/failover-budget'
            '/actions/workflows/test.yml/badge.svg',
            'https://hub.xerj.org/contributors/rahmankhanjohn/badge.svg',
            'https://gitmanual.com/rahmankhanjohn/failover-budget/badge.svg',
        }
        for label, url in badges:
            with self.subTest(label=label):
                self.assertTrue(
                    url in non_shields
                    or re.match(r'https://img\.shields\.io/(?:badge|github)/[^/?#]+', url),
                    '%s badge image points at %s. Use a Shields image endpoint '
                    'or an approved non-Shields badge URL.' % (label, url),
                )

    def test_dynamic_badges_point_at_shield_image_endpoints(self):
        text = Path('README.md').read_text(encoding='utf-8')
        cases = {
            'GitHub stars': 'https://img.shields.io/github/stars/'
                            'rahmankhanjohn/failover-budget?style=social',
            'Last commit': 'https://img.shields.io/github/last-commit/'
                           'rahmankhanjohn/failover-budget/main',
        }
        for label, expected in cases.items():
            with self.subTest(label=label):
                pattern = r'!\[{0}\]\((?P<url>[^)]+)\)'.format(re.escape(label))
                match = re.search(pattern, text)
                self.assertIsNotNone(
                    match, 'README.md has no image markdown for %s' % label
                )
                url = match.group('url')
                self.assertTrue(
                    url.startswith('https://img.shields.io/'),
                    '%s badge points at %s, which is not a shields.io image'
                    % (label, url),
                )
                self.assertEqual(
                    url, expected,
                    '%s badge URL is %s, expected the shields.io GitHub endpoint %s'
                    % (label, url, expected),
                )