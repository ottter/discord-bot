"""Show the commands registered by the currently loaded extensions."""
import discord
from discord import app_commands
from discord.ext import commands


def visible(command, ctx):
    """Respect server-only groups and the command's default permission hints."""
    while command is not None:
        if command.guild_only and ctx.guild is None:
            return False
        if command.default_permissions and not ctx.permissions.is_superset(
                command.default_permissions):
            return False
        command = command.parent
    return True


class Help(commands.Cog):
    """One help listing for prefix and slash commands."""

    @commands.hybrid_command(name='help', description='List commands or look up a group')
    @app_commands.describe(topic='Command or group name, for example krillion')
    async def show_help(self, ctx: commands.Context, *, topic: str = ''):
        """List active slash commands, optionally filtered by group or command."""
        topic = topic.strip().lstrip('/').casefold()
        pages = commands.Paginator(prefix=None, suffix=None)
        for command in sorted(ctx.bot.tree.walk_commands(), key=lambda c: c.qualified_name):
            if isinstance(command, app_commands.Group) or not visible(command, ctx):
                continue
            name = command.qualified_name
            if topic and name != topic and not name.startswith(topic + ' '):
                continue
            pages.add_line(f'`/{name}` — {command.description}')

        for page in pages.pages or ['No matching command. Try `/help` for the full list.']:
            await ctx.send(page, ephemeral=True, allowed_mentions=discord.AllowedMentions.none())


async def setup(bot):
    """Register the help cog with the extension loader."""
    await bot.add_cog(Help())
