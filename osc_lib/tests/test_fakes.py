# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

import argparse
import logging

from cliff import app
from cliff import command

from osc_lib.test import base
from osc_lib.test import fakes


class TestFakeStdout(base.TestCase):
    def test_write(self) -> None:
        stdout = fakes.FakeStdout()

        self.assertEqual(6, stdout.write('hello '))
        self.assertEqual(5, stdout.write('world'))

        self.assertEqual(['hello ', 'world'], stdout.content)
        self.assertEqual('hello world', stdout.make_string())
        self.assertEqual('hello world', stdout.getvalue())
        stdout.flush()


class TestFakeLog(base.TestCase):
    def test_messages(self) -> None:
        log = fakes.FakeLog()

        self.assertIsInstance(log, logging.Logger)
        for level in ('debug', 'info', 'warning', 'error', 'critical'):
            getattr(log, level)('hello %s', 'world')
            self.assertEqual('hello %s', log.messages[level])

    def test_object_message(self) -> None:
        log = fakes.FakeLog()
        message = object()

        log.info(message)

        self.assertIs(message, log.messages['info'])


class TestFakeApp(base.TestCase):
    def test_app(self) -> None:
        stdout = fakes.FakeStdout()
        log = fakes.FakeLog()

        fake_app = fakes.FakeApp(stdout, log)

        self.assertIsInstance(fake_app, app.App)
        self.assertIs(stdout, fake_app.stdout)
        self.assertIs(log, fake_app.log)
        self.assertEqual({}, fake_app.api_version)
        self.assertIsInstance(fake_app.parser, argparse.ArgumentParser)

    def test_command(self) -> None:
        class TestCommand(command.Command):
            def take_action(self, parsed_args: argparse.Namespace) -> None:
                self.app.stdout.write('hello')

        stdout = fakes.FakeStdout()
        fake_app = fakes.FakeApp(stdout, fakes.FakeLog())
        cmd = TestCommand(fake_app, None)

        cmd.take_action(argparse.Namespace())

        self.assertIs(fake_app, cmd.app)
        self.assertEqual('hello', stdout.getvalue())

    def test_command_hooks(self) -> None:
        class TestCommand(command.Command):
            def take_action(self, parsed_args: argparse.Namespace) -> None:
                pass

        fake_app = fakes.FakeApp(fakes.FakeStdout(), fakes.FakeLog())

        cmd = TestCommand(fake_app, None, cmd_name='test')

        self.assertIs(fake_app, cmd.app)
