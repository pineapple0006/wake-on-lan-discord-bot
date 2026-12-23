import json
import os

import discord
import wakeonlan
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

computers: dict[str, dict[str, dict[str, str]]] = {}
with open("computers.json", "r") as f:
    computers = json.load(f)

load_dotenv()

TOKEN = str(os.getenv("TOKEN"))

bot = commands.Bot(command_prefix="!", intents=discord.Intents.default())


def save_computers():
    print("Saving computers...")
    with open("computers.json", "w+") as f:
        json.dump(computers, f)
    print("Done saving computers.")


@bot.event
async def on_ready():
    print("Syncing bot tree...")
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} commands.")
    print("Bot is ready.")


@bot.tree.command(name="add", description="Add a computer.")
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.user_install()
async def add(
    user: discord.Interaction,
    computer_name: str,
    ip_address: str,
    mac_address: str,
):
    computer_name = computer_name.replace(" ", "").title()
    if computers.get(str(user.user.id), None) == None:
        computers[str(user.user.id)] = {}

    print(
        f"""
    -------- Adding computer --------
    Name:\t{computer_name}
    IP:\t\t{ip_address}
    MAC:\t{mac_address}
    ---------------------------------
    """
    )

    computers[str(user.user.id)][computer_name] = {"ip": ip_address, "mac": mac_address}
    print("Done adding computer.")

    save_computers()

    await user.response.send_message(
        f"Successfully added {computer_name} with IP address {ip_address} and MAC address {mac_address} to your computers!",
        ephemeral=True,
    )


@bot.tree.command(name="remove", description="Remove a computer.")
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.user_install()
async def remove(user: discord.Interaction, computer_name: str):
    computer_name = computer_name.replace(" ", "").title()
    computer_list = computers.get(str(user.user.id), None)
    if computer_list == None:
        computers[str(user.user.id)] = {}
        await user.response.send_message(
            "You haven't added any computers yet! You can add a computer with '/add'",
            ephemeral=True,
        )
        return

    computer = computer_list.get(computer_name)
    if computer == None:
        await user.response.send_message(
            f"You don't have a computer named '{computer_name}'.",
            ephemeral=True,
        )
        return

    print(f"Removing computer: '{computer_name}'.")
    computers[str(user.user.id)].pop(computer_name)
    print("Done removing computer.")

    save_computers()

    await user.response.send_message(
        f"Successfully removed '{computer_name}' from your computers!",
        ephemeral=True,
    )


@bot.tree.command(name="list", description="Lists all available computers.")
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.user_install()
async def list(user: discord.Interaction):
    computer_list = computers.get(str(user.user.id), None)
    if computer_list == None or not len(computer_list.keys()):
        computers[str(user.user.id)] = {}
        await user.response.send_message(
            "You haven't added any computers yet! You can add a computer with '/add'",
            ephemeral=True,
        )
        return

    await user.response.send_message(
        f"## Your computers:\n- {'\n- '.join(computer_list.keys())}",
        ephemeral=True,
    )


@bot.tree.command(name="wake", description="Wakes the specified computer.")
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.user_install()
async def wake(user: discord.Interaction, computer_name: str):
    computer_name = computer_name.replace(" ", "").title()
    computer = computers[str(user.user.id)].get(computer_name, None)
    if computer == None:
        await user.response.send_message(
            f"You don't have a computer named '{computer_name}'. Do '/list' to see your computers.",
            ephemeral=True,
        )
        return

    wakeonlan.wake(computer["mac"], host=computer["ip"])
    await user.response.send_message(
        f"Successfully sent wake signal to '{computer_name}'.",
        ephemeral=True,
    )


bot.run(token=TOKEN)
