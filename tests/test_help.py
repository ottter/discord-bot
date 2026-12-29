"""Exercise both registrations and the help replies without logging in."""
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

import discord
from discord import app_commands
from discord.ext import commands


class HelpTests(unittest.IsolatedAsyncioTestCase):
    """Use the real command tree with one server-only group."""

    ctx: SimpleNamespace

    async def asyncSetUp(self):
        bot = commands.Bot(command_prefix='.', intents=discord.Intents.none(), help_command=None)
        await self.enterAsyncContext(bot)
        await bot.load_extension('modules.base.help')
        group = app_commands.Group(name='scores', description='Scores', guild_only=True)

        @group.command()
        async def today(_interaction):
            """Show the scores."""

        @group.command()
        @app_commands.default_permissions(manage_guild=True)
        async def settings(_interaction):
            """Change settings."""

        bot.tree.add_command(group)
        self.ctx = SimpleNamespace(bot=bot, guild=object(), permissions=discord.Permissions.none(),
                                   send=AsyncMock())

    async def reply(self, topic=''):
        """Return the text sent by the registered prefix command."""
        await self.ctx.bot.get_command('help')(self.ctx, topic=topic)
        return self.ctx.send.await_args.args[0]

    async def test_server(self):
        """Register both forms and show only the matching, permitted commands."""
        self.assertIsNotNone(self.ctx.bot.tree.get_command('help'))
        self.assertEqual(await self.reply('/SCORES'), '`/scores today` — Show the scores.')
        self.ctx.permissions.manage_guild = True
        self.assertIn('/scores settings', await self.reply())

    async def test_direct_message(self):
        """Skip server groups in DMs and give a useful fallback for unknown names."""
        self.ctx.guild = None
        self.assertNotIn('/scores', await self.reply())
        self.assertIn('No matching command', await self.reply('unknown'))
