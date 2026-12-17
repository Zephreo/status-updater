## Overview

TODO

## Setting up the Bot

To setup the bot

### 1. SteamCMD (Optional)

- [Download SteamCMD](https://developer.valvesoftware.com/wiki/SteamCMD#Downloading_SteamCMD).
- Add the `SteamCMD` folder path to your system's environment variable (`PATH`).

### 2. Install Python 3.10+
Including the pip Python package manager and the Python virtual environment module.
```bash
TODO
```

### 3. Create a Python virtual environment called "venv"
```bash
TODO
```

### 4. Activate the virtual environment
(Note: Every time you run the bot you'll need to make sure you're inside the virtual environment by running this command. You can confirm it was successful by noticing your terminal prefix has changed to "venv")
```bash
pipenv shell
pipenv install
```

### 5. Install dependencies into the virtual environment.
```bash
pip3 install discord.py python-dotenv aiohttp pillow
```

### 6. Create a .env file
Create a .env file that contains the bot's token and a data.json file that contains the data required for the bot to work. See below for the format of these files.
- `.env`
```
 DISCORD_TOKEN=<Discord Bot Token>
 STEAM_KEY=<Steam Key>
 ROBLOX_COOKIE=<Value of the Roblox .ROBLOSECURITY cookie>
 X_SUPER_PROPERTIES=<Valid Discord super properties of bot>
 ADMIN_USER_IDS=<Comma-separated Discord user IDs of the admins, who can run commands that change things>
```
`ROBLOX_COOKIE` is required for Roblox game detection. If left empty, Roblox polling is disabled. Keep this cookie private and replace it if Roblox rejects the session. Cookie rotations are saved automatically to `.env` so they survive a bot restart.

To copy the cookie with Tampermonkey:

1. Install [roblox-cookie.user.js](roblox-cookie.user.js) by creating a new userscript in Tampermonkey and pasting the file's contents.
2. Sign in to Roblox, open the Tampermonkey menu on `www.roblox.com`, and select **Copy ROBLOX_COOKIE for .env**.
3. Replace the entire `ROBLOX_COOKIE=` line in `.env` with the copied text, then restart the bot.

Roblox's session cookie is HttpOnly. If Tampermonkey cannot access it, its advanced settings may provide Security → Allow scripts to access cookies → All. Some versions require [Tampermonkey Beta](https://www.tampermonkey.net/documentation.php?q=GM_cookie). Restore the previous permission setting after copying, as it also applies to other userscripts. You can also copy the cookie using your browser's developer tools.

Commands can be used from a user install too, so enable **User Install** under Installation in the Discord Developer Portal.

### 7. Run the bot.
```bash
python .\main.py
```

## Usage

TODO