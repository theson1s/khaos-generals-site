import discord
from discord.ext import commands
from discord.ui import Button, View
from discord import app_commands
import aiohttp
import io
import json
import os
import asyncio
import re
import uuid
from datetime import datetime, timedelta

# Setup
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

STRIKES_FILE = 'strikes.json'
MAX_STRIKES = 3
KG_ROLE_ID = 1472350053296242698
LOG_CHANNEL_ID = 1500853001999483041
APPLICATION_ROLE_ID = 1458476438008234231
APPLICATION_REVIEW_CHANNEL_ID = 1458476438805020725
DM_LOG_CHANNEL_ID = 1458476438805020725
LOA_REVIEW_CHANNEL_ID = 1458476438805020725

# Warn system
WARNINGS_FILE = 'warnings.json'
DM_LOGS_FILE = 'dm_logs.json'
POLLS_FILE = 'polls.json'
LOA_REQUESTS_FILE = 'loa_requests.json'
TRAINING_SESSIONS_FILE = 'training_sessions.json'
ACTIVITY_FILE = 'activity.json'
MAX_WARNINGS = 5

ALLIANCE_DATABASE = [
    {
        'name': '剣聖隊 • Kensei-Tai',
        'status': 'Allied',
        'roblox_url': 'https://www.roblox.com/communities/381594149/Kensei-Tai#!/about',
        'leader_url': 'https://www.roblox.com/users/471541521/profile',
        'trello_url': 'https://trello.com/c/Bcnpfswv',
    },
    {
        'name': 'Chosen Devils | 選ばれた悪魔',
        'status': 'Allied',
        'roblox_url': 'https://www.roblox.com/communities/1051291555/Chosen-Devils#!/about',
        'leader_url': 'https://www.roblox.com/users/5501291398/profile',
        'trello_url': 'https://trello.com/c/TJWkCxB4',
    },
    {
        'name': 'Meowfia.',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/35765418/Meowfia#!/about',
        'leader_url': 'https://www.roblox.com/users/4744871019/profile',
        'trello_url': 'https://trello.com/c/8MAAJJYr',
    },
    {
        'name': 'Takahashi-Kai',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/222901971/Takahashi-Kai#!/about',
        'leader_url': 'https://www.roblox.com/users/9925060114/profile',
        'trello_url': 'https://trello.com/c/gwXO3der',
    },
    {
        'name': '市和会 Ichiwa-Kai',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/13167819/Ichiwa-Kai#!/about',
        'leader_url': 'https://www.roblox.com/users/106273005/profile',
        'trello_url': 'https://trello.com/c/OpNkzELx',
    },
    {
        'name': '| CHASERS | チェイサー',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/16357730/CHASERS#!/about',
        'leader_url': 'https://www.roblox.com/users/2446352849/profile',
        'trello_url': 'https://trello.com/c/Ym0s7TAS',
    },
    {
        'name': '池田 一家 Ikeda-ikka',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/13835630/Ikeda-ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/1921057627/profile',
        'trello_url': 'https://trello.com/c/bLqtQMuQ',
        'note': 'Kill on sight',
    },
    {
        'name': '鬼沢一家 Onizawa-Ikka',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/1020611509/Onizawa-Ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/768287059/profile',
        'trello_url': 'https://trello.com/c/LPy4qlf4',
    },
    {
        'name': '榎本一家 | Enomoto-ikka',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/35488582/Enomoto-ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/343495007/profile',
        'trello_url': 'https://trello.com/c/bvP1Azum',
    },
    {
        'name': 'Michitaka-ikka 高松一族',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/33198013/Michitaka-ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/1488839731/profile',
        'trello_url': 'https://trello.com/c/KB8jqJvr',
        'note': 'Subsidiaries are listed on the Trello record',
    },
    {
        'name': 'Kilihito.',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/14019766/Kilihito#!/about',
        'leader_url': 'https://www.roblox.com/users/4978946030/profile',
        'trello_url': 'https://trello.com/c/uJcvGSRJ',
    },
    {
        'name': 'CATHEDRΑL',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/34645685/CATHEDR-L#!/affiliates',
        'leader_url': 'https://www.roblox.com/users/5008342513/profile',
        'trello_url': 'https://trello.com/c/MlHn41dW',
        'note': 'Subdivisions are listed on the Trello record',
    },
    {
        'name': 'Aldmyr Family',
        'status': 'Opposition',
        'roblox_url': 'https://www.roblox.com/communities/15872214/Aldmyr-Family#!/about',
        'leader_url': 'https://www.roblox.com/users/410229788/profile',
        'trello_url': 'https://trello.com/c/0S6eGCev',
        'note': 'KG database override: opposition',
    },
    {
        'name': 'Valhalla｜天使たち',
        'aliases': ['Valhala'],
        'status': 'Neutral',
        'roblox_url': 'https://www.roblox.com/share/g/2681641',
        'leader_url': 'https://www.roblox.com/users/1295520896/profile',
        'trello_url': 'https://trello.com/c/WJLesIZH',
        'note': 'KG database override: not opposition',
    },
    {
        'name': 'Shigaki-Ikka 志垣一家',
        'status': 'Neutral',
        'roblox_url': 'https://www.roblox.com/communities/14440827/Shigaki-Ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/3322735435/profile',
        'trello_url': 'https://trello.com/c/bnTrh3vm',
    },
    {
        'name': '雪竜一家ㆍSetsuryu-Ikka',
        'status': 'Neutral',
        'roblox_url': 'https://www.roblox.com/communities/985657070/Setsuryu-Ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/581306271/profile',
        'trello_url': 'https://trello.com/c/TKK0ZY1X',
        'note': 'Subsidiaries are listed on the Trello record',
    },
    {
        'name': 'Osaka Kurogane-kai 黒鉄会',
        'status': 'Neutral',
        'roblox_url': 'https://www.roblox.com/communities/35788564/Osaka-Kurogane-kai#!/about',
        'leader_url': 'https://www.roblox.com/users/7237763077/profile',
        'trello_url': 'https://trello.com/c/glsAGN0g',
    },
    {
        'name': '真田一家 | Sanada-ikka',
        'status': 'Disbanded',
        'roblox_url': 'https://www.roblox.com/communities/777386797/Sanada-ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/1602726872/profile',
        'trello_url': 'https://trello.com/c/cBD7OupK',
    },
    {
        'name': '工藤会 | Kudo-kai',
        'status': 'Disbanded',
        'roblox_url': 'https://www.roblox.com/communities/511692807/Kudo-kai#!/about',
        'leader_url': 'https://www.roblox.com/users/1232503946/profile',
        'trello_url': 'https://trello.com/c/TFU7MneB',
    },
    {
        'name': 'Batman Incorporated',
        'status': 'Disbanded',
        'roblox_url': 'https://www.roblox.com/communities/17081841/B-tman-Incorporated#!/about',
        'leader_url': 'https://www.roblox.com/users/1397934618/profile',
        'trello_url': 'https://trello.com/c/LlCoXDaI',
    },
    {
        'name': '小桜一家 l Kozakura-Ikka',
        'status': 'Disbanded',
        'roblox_url': 'https://www.roblox.com/communities/957196347/l-Kozakura-Ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/2496810584/profile',
        'trello_url': 'https://trello.com/c/0rkX2ZG2',
    },
    {
        'name': '森山一家 Moriyama-ikka',
        'status': 'Disbanded',
        'roblox_url': 'https://www.roblox.com/communities/431947337/Moriyama-ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/1820023075/profile',
        'trello_url': 'https://trello.com/c/H1Z48ytU',
    },
    {
        'name': '岡山一家 Okayama-ikka',
        'status': 'Disbanded',
        'roblox_url': 'https://www.roblox.com/communities/34958323/Okayama-ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/662339/profile',
        'trello_url': 'https://trello.com/c/yrciGtR3',
    },
    {
        'name': '村山一家 Murayama - Ikka',
        'status': 'Disbanded',
        'roblox_url': 'https://www.roblox.com/communities/35766674/Murayama-Ikka#!/about',
        'leader_url': 'https://www.roblox.com/users/2377686931/profile',
        'trello_url': 'https://trello.com/c/hsHDRpDt',
    },
]

def load_strikes():
    if os.path.exists(STRIKES_FILE):
        with open(STRIKES_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_strikes(strikes):
    with open(STRIKES_FILE, 'w') as f:
        json.dump(strikes, f, indent=2)

def load_warnings():
    if os.path.exists(WARNINGS_FILE):
        with open(WARNINGS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_warnings(warnings):
    with open(WARNINGS_FILE, 'w') as f:
        json.dump(warnings, f, indent=2)

def load_dm_logs():
    if os.path.exists(DM_LOGS_FILE):
        try:
            with open(DM_LOGS_FILE, 'r') as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []
    return []

def save_dm_logs(logs):
    with open(DM_LOGS_FILE, 'w') as f:
        json.dump(logs, f, indent=2)

def load_polls():
    if os.path.exists(POLLS_FILE):
        try:
            with open(POLLS_FILE, 'r') as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}
    return {}

def save_polls(polls):
    with open(POLLS_FILE, 'w') as f:
        json.dump(polls, f, indent=2)

def load_json_dict(file_path):
    if os.path.exists(file_path):
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}
    return {}

def save_json_dict(file_path, data):
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)

strikes = load_strikes()
warnings = load_warnings()
dm_logs = load_dm_logs()
active_polls = load_polls()
loa_requests = load_json_dict(LOA_REQUESTS_FILE)
training_sessions = load_json_dict(TRAINING_SESSIONS_FILE)
activity_data = load_json_dict(ACTIVITY_FILE)

POLL_OPTIONS = {
    'dt': {
        'nova-station': {
            'name': 'Nova Station',
            'team_size': '6v6 to 8v8',
            'universe_id': 9570321297,
            'place_id': 118987827318205,
            'creator': 'Imperium of Vultar',
            'summary': 'A 6v6 to 8v8 underground station battle beneath Mataro Hive on Novalis.',
        },
        'onyx-citadel': {
            'name': 'Onyx Citadel',
            'team_size': '10v10 to 12v12',
            'universe_id': 7785392259,
            'place_id': 70983359460672,
            'creator': 'Imperium of Vultar',
            'summary': 'A 10v10 to 12v12 submerged research bastion built around advanced intelligence cores.',
        },
        'surrex-assembly': {
            'name': 'Surrex Assembly',
            'team_size': '10v10 to 15v15',
            'universe_id': 7785447625,
            'place_id': 106608091105526,
            'creator': 'Imperium of Vultar',
            'summary': 'A 10v10 to 15v15 industrial war-machine assembly complex on Surrex-9.',
        },
        'mataro-defense': {
            'name': 'Mataro Defense Training',
            'team_size': '8v12 to 12v15',
            'universe_id': 8136878028,
            'place_id': 82023579765520,
            'creator': 'Imperium of Vultar',
            'summary': 'An asymmetric fortress defense map built for roughly 8v12 through 12v15.',
        },
        'overwatch-defense': {
            'name': 'Overwatch Defense Training',
            'team_size': '12v12',
            'universe_id': 8796119295,
            'place_id': 117954931852402,
            'creator': 'Imperium of Vultar',
            'summary': 'A 12v12 defense post overlooking the hive cities of Shrine World Chronos.',
        },
        'vultarian-pitgrounds': {
            'name': 'Vultarian Pitgrounds',
            'team_size': 'Flexible teams',
            'universe_id': 9075325590,
            'place_id': 111392438943897,
            'creator': 'Imperium of Vultar',
            'summary': 'A close-quarters firebase maintenance pit on the Runeworld of Gilead.',
        },
        'silo-defense': {
            'name': 'Silo Defense Training',
            'team_size': '4v4 to 8v8',
            'universe_id': 9325421763,
            'place_id': 100112194136333,
            'creator': 'Imperium of Vultar',
            'summary': 'A 4v4 to 8v8 underground missile installation on the industrial world of Azkalon.',
        },
    },
    'operational': {
        'shinjuku-1988': {
            'name': 'SHINJUKU 1988',
            'universe_id': 5946282691,
            'place_id': 17375940438,
            'creator': 'Dapper Dog Productions',
            'summary': 'An atmospheric urban combat experience set in the neon-lit Sleepless Town.',
        },
        'miami': {
            'name': 'Miami 1986',
            'universe_id': 1607766219,
            'place_id': 4780772099,
            'creator': 'Miami 1986',
            'summary': 'An open-world 1980s Miami experience featuring South Beach, faction conflict, law enforcement, nightlife, and a military warzone.',
        },
        'clark-county': {
            'name': 'Clark County',
            'universe_id': 5694767557,
            'place_id': 16541340872,
            'creator': 'State of Mayflower',
            'summary': 'An early-2000s county roleplay environment centered on Lander and Mersea.',
        },
    },
}

POLL_LOCK = asyncio.Lock()

# Nickname role map. Role names are matched after removing leading bullets.
ROLE_NICKNAME_MAP = {
    "Divine General": "[DG]",
    "Warbound Sovereign": "[WS]",
    "Divine Commander": "[DC]",
    "Warlord": "[WL]",
    "Major": "[MJ]",
    "Server Oversight": "[SO]",
    "War Oversight": "[WO]",
    "Regent of War": "[RW]",
    "Battle Captain": "[BC]",
    "Field Commander": "[FC]",
    "Field Specialist": "[FS]",
    "Operations Leader": "[OL]",
    "Tactical Operative": "[TO]",
    "Squad Leader": "[SL]",
    "Senior Operative": "[SNR]",
    "Operative": "[OP]",
    "Junior Operative": "[JO]",
    "Trooper": "[TR]",
    "Cadet": "[CD]",
    "Recruit": "[RC]",
    "Prospect": "[PR]",
}

# Highest priority first.
ROLE_PRIORITY_ORDER = [
    "Divine General",
    "Warbound Sovereign",
    "Divine Commander",
    "Warlord",
    "Major",
    "Server Oversight",
    "War Oversight",
    "Regent of War",
    "Battle Captain",
    "Field Commander",
    "Field Specialist",
    "Operations Leader",
    "Tactical Operative",
    "Squad Leader",
    "Senior Operative",
    "Operative",
    "Junior Operative",
    "Trooper",
    "Cadet",
    "Recruit",
    "Prospect",
]

NICKNAME_PREFIX_RE = re.compile(r'^\[[A-Z0-9]{1,4}\]\s+')

def clean_role_name(role_name: str):
    return re.sub(r'^[\s•·]+', '', role_name).strip()

def strip_role_prefix(display_name: str):
    while NICKNAME_PREFIX_RE.match(display_name):
        display_name = NICKNAME_PREFIX_RE.sub('', display_name, count=1)
    return display_name.strip()

def parse_bloxlink_nickname(display_name: str):
    cleaned_name = strip_role_prefix(display_name)
    cleaned_name = re.sub(r'[\s(]+$', '', cleaned_name).strip()
    name_parts = re.split(r'\s{2,}', cleaned_name, maxsplit=1)
    identity = re.sub(r'\s+', ' ', name_parts[0]).strip()
    group_rank = None

    if len(name_parts) == 2 and name_parts[1].strip():
        group_rank = name_parts[1].strip().strip('()').strip()

    double_match = re.fullmatch(r'(.*?)\s*\(([^()]*)\)\s*\(([^()]*)\)', identity)
    if double_match:
        return (
            double_match.group(1).strip(),
            double_match.group(2).strip(),
            group_rank or double_match.group(3).strip(),
        )

    single_match = re.fullmatch(r'(.*?)\s*\(([^()]*)\)', identity)
    if single_match:
        return single_match.group(1).strip(), single_match.group(2).strip(), group_rank

    identity_parts = identity.split()
    if len(identity_parts) >= 2:
        return ' '.join(identity_parts[:-1]), identity_parts[-1], group_rank

    return identity, None, group_rank

def build_role_nickname(shortform: str, display_name: str, fallback_name: str):
    roblox_display_name, roblox_username, group_rank = parse_bloxlink_nickname(display_name)
    roblox_display_name = roblox_display_name or fallback_name
    prefix = f"{shortform} "
    identity = roblox_display_name
    if roblox_username:
        identity = f"{identity} ({roblox_username})"

    nickname = f"{prefix}{identity}"
    if group_rank and len(f"{nickname} ({group_rank})") <= 32:
        return f"{nickname} ({group_rank})"
    if len(nickname) <= 32:
        return nickname

    if roblox_username:
        username_suffix = f" ({roblox_username})"
        display_budget = 32 - len(prefix) - len(username_suffix)
        if display_budget > 0:
            shortened_display = roblox_display_name[:display_budget].rstrip()
            return f"{prefix}{shortened_display}{username_suffix}"

        username_budget = max(1, 32 - len(prefix) - 2)
        return f"{prefix}({roblox_username[:username_budget]})"

    return f"{prefix}{roblox_display_name}"[:32].rstrip()

def clean_role_name(role_name: str):
    cleaned = re.sub(r'^[^\w-]+', '', role_name).strip()
    return re.sub(r'\s+', ' ', cleaned).lower()

def is_divider_role(role_name: str):
    cleaned = re.sub(r'^[^\w-]+', '', role_name).strip()
    return len(cleaned) > 1 and cleaned.startswith('-') and cleaned.endswith('-')

def get_member_role_shortform(member: discord.Member):
    role_shortforms = {
        clean_role_name(role_name): shortform
        for role_name, shortform in ROLE_NICKNAME_MAP.items()
    }
    matching_roles = [
        role
        for role in member.roles
        if not is_divider_role(role.name)
        and clean_role_name(role.name) in role_shortforms
    ]
    if not matching_roles:
        return None

    highest_role = max(matching_roles, key=lambda role: role.position)
    return role_shortforms[clean_role_name(highest_role.name)]

# Helper functions
def parse_duration(duration_str: str):
    if not duration_str or duration_str.lower() == 'permanent':
        return None
    match = re.match(r'(\d+)([dhms])', duration_str.lower())
    if not match:
        return None
    value = int(match.group(1))
    unit = match.group(2)
    if unit == 'd': return value * 86400
    if unit == 'h': return value * 3600
    if unit == 'm': return value * 60
    if unit == 's': return value
    return None

def format_duration(seconds: int):
    if not seconds: return "Permanent"
    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    parts = []
    if days > 0: parts.append(f"{days}d")
    if hours > 0: parts.append(f"{hours}h")
    if minutes > 0: parts.append(f"{minutes}m")
    if secs > 0 and not parts: parts.append(f"{secs}s")
    return " ".join(parts) if parts else "Permanent"

async def update_nickname_with_roles(member: discord.Member):
    highest_role_shortform = get_member_role_shortform(member)
    if highest_role_shortform:
        new_nickname = build_role_nickname(
            highest_role_shortform,
            member.display_name,
            member.name,
        )
        if member.nick != new_nickname:
            try:
                await member.edit(nick=new_nickname)
            except:
                pass
    else:
        if member.nick and NICKNAME_PREFIX_RE.match(member.nick):
            cleaned_nickname = strip_role_prefix(member.nick)
            cleaned_nickname = re.sub(r'[\s(]+$', '', cleaned_nickname).strip()
            new_nickname = cleaned_nickname[:32] if cleaned_nickname and cleaned_nickname != member.name else None
            try:
                await member.edit(nick=new_nickname)
            except:
                pass

async def log_strike(user: discord.User, author: discord.User, reason: str, strike_count: int):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    if not log_channel:
        return
    # Prevent rate limiting
    await asyncio.sleep(0.5)

    if strike_count == 1:
        color = discord.Color.yellow()
        warning = "First strike - Warning"
    elif strike_count == 2:
        color = discord.Color.orange()
        warning = "Second strike - Final warning"
    else:
        color = discord.Color.red()
        warning = "Third strike - Action required"

    log_embed = discord.Embed(title="Strike Logged", description=f"{user.mention} has received a strike.", color=color, timestamp=datetime.now())
    log_embed.add_field(name="User", value=f"{user.name} ({user.id})", inline=True)
    log_embed.add_field(name="Issued By", value=f"{author.name} ({author.id})", inline=True)
    log_embed.add_field(name="Total Strikes", value=f"{strike_count}/{MAX_STRIKES}", inline=True)
    log_embed.add_field(name="Reason", value=reason, inline=False)
    log_embed.add_field(name="Warning Level", value=warning, inline=False)
    if user.avatar:
        log_embed.set_thumbnail(url=user.avatar.url)

    await log_channel.send(embed=log_embed)

async def log_warning(user: discord.User, author: discord.User, reason: str, warn_count: int):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    if not log_channel:
        return
    await asyncio.sleep(0.5)

    if warn_count >= MAX_WARNINGS:
        color = discord.Color.red()
        level = "Warning limit reached"
    elif warn_count >= 3:
        color = discord.Color.orange()
        level = "Multiple warnings"
    else:
        color = discord.Color.yellow()
        level = "Minor warning"

    log_embed = discord.Embed(title="Warning Logged", description=f"{user.mention} has been warned.", color=color, timestamp=datetime.now())
    log_embed.add_field(name="User", value=f"{user.name} ({user.id})", inline=True)
    log_embed.add_field(name="Issued By", value=f"{author.name} ({author.id})", inline=True)
    log_embed.add_field(name="Total Warnings", value=f"{warn_count}/{MAX_WARNINGS}", inline=True)
    log_embed.add_field(name="Reason", value=reason, inline=False)
    log_embed.add_field(name="Level", value=level, inline=False)
    if user.avatar:
        log_embed.set_thumbnail(url=user.avatar.url)
    await log_channel.send(embed=log_embed)

KG_APPLICATION_QUESTIONS = [
    (
        "What region are you currently located in?",
        "Specify your general region (for example: NA, EU, Asia, SA, OCE, etc.). "
        "You may also include your country and time zone if you are comfortable sharing them.",
    ),
    (
        "What is the username of the member who recruited you?",
        "Provide their Roblox or Discord username and, if possible, their unique identifier "
        "(Roblox profile link or Discord tag).",
    ),
    (
        "Have you set the KG group as your primary group on Roblox?",
        "If not, are you willing to set it as primary? You can find the group here:\n"
        "https://www.roblox.com/communities/538400228/KG-Syndicate#!/about",
    ),
    (
        "What is your Roblox username?",
        "Include your exact username and, if possible, a link to your Roblox profile.",
    ),
    (
        "Will you be able to remain active in the group?",
        "Please explain your answer.",
    ),
    (
        "Tell us about your availability and previous clanning experience.",
        "Include how often you are online (days per week and average hours per day), the times "
        "you are usually available in your time zone, previous groups or clans, ranks held, "
        "and activities you participated in such as trainings, raids, events, or leadership.",
    ),
    (
        "Are you comfortable with the group's language and humor?",
        "The group may use sensitive or potentially offensive language and jokes, including "
        "slurs, in a non-serious context. Are you aware of this and personally okay with being "
        "in that environment? Mention any boundaries or topics you are not comfortable with.",
    ),
]

ACTIVE_APPLICATIONS = set()
DECIDED_APPLICATION_MESSAGES = set()
APPLICATION_ANSWER_TIMEOUT = 900
APPLICATION_REVIEW_SEND_LOCK = asyncio.Lock()

async def send_application_for_review(user: discord.User, guild: discord.Guild, answers):
    review_channel = bot.get_channel(APPLICATION_REVIEW_CHANNEL_ID)
    if not review_channel:
        try:
            review_channel = await bot.fetch_channel(APPLICATION_REVIEW_CHANNEL_ID)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            return False

    summary = discord.Embed(
        title="KG Application Review",
        description="Pending administrator review.",
        color=discord.Color.blurple(),
        timestamp=datetime.now(),
    )
    summary.add_field(name="Discord User", value=f"{user.mention}\n{user}", inline=True)
    summary.add_field(name="Discord ID", value=str(user.id), inline=True)
    summary.add_field(name="Server", value=guild.name, inline=False)
    summary.set_footer(text=f"Applicant ID: {user.id}")
    if user.display_avatar:
        summary.set_thumbnail(url=user.display_avatar.url)

    allowed_mentions = discord.AllowedMentions.none()
    async with APPLICATION_REVIEW_SEND_LOCK:
        review_message = await review_channel.send(
            embed=summary,
            view=KGApplicationReviewView(),
            allowed_mentions=allowed_mentions,
        )

        for index, ((question, _), answer) in enumerate(zip(KG_APPLICATION_QUESTIONS, answers), 1):
            answer_embed = discord.Embed(
                title=f"Application Answer {index}/{len(KG_APPLICATION_QUESTIONS)}",
                description=f"**{question}**\n\n{answer[:3900]}",
                color=discord.Color.blurple(),
            )
            answer_embed.set_footer(text=f"Applicant: {user} | Discord ID: {user.id}")
            await review_channel.send(
                embed=answer_embed,
                reference=review_message.to_reference(fail_if_not_exists=False),
                allowed_mentions=allowed_mentions,
            )

    return True

async def assign_application_role(user: discord.User, guild: discord.Guild):
    role = guild.get_role(APPLICATION_ROLE_ID)
    if not role:
        return False, "The application role could not be found."

    member = guild.get_member(user.id)
    if not member:
        try:
            member = await guild.fetch_member(user.id)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            return False, "Your server membership could not be found."

    bot_member = guild.me or guild.get_member(bot.user.id)
    if not bot_member or role.position >= bot_member.top_role.position:
        return False, "The bot's role must be above the application role."

    try:
        await member.add_roles(role, reason="KG application accepted")
    except discord.Forbidden:
        return False, "The bot needs permission to manage this role."
    except discord.HTTPException:
        return False, "Discord returned an error while assigning the role."

    return True, role.name

async def run_kg_application(user: discord.User, guild: discord.Guild, interaction: discord.Interaction):
    try:
        dm_channel = await user.create_dm()
        intro = discord.Embed(
            title="THE KG APPLICATION",
            description=(
                "Answer each question by replying in this DM. The next question will only appear "
                "after you answer the current one. Type `cancel` at any time to stop."
            ),
            color=discord.Color.green(),
        )
        await dm_channel.send(embed=intro)

        answers = []
        for index, (question, details) in enumerate(KG_APPLICATION_QUESTIONS, 1):
            question_embed = discord.Embed(
                title="THE KG APPLICATION",
                description=(
                    f"**{index}/{len(KG_APPLICATION_QUESTIONS)}: {question}**\n\n"
                    f"{details}\n\nReply to this DM with your answer."
                ),
                color=discord.Color.green(),
            )
            await dm_channel.send(embed=question_embed)

            def answer_check(message):
                return message.author.id == user.id and message.channel.id == dm_channel.id

            try:
                response = await bot.wait_for(
                    "message",
                    check=answer_check,
                    timeout=APPLICATION_ANSWER_TIMEOUT,
                )
            except asyncio.TimeoutError:
                await dm_channel.send(
                    "Your application timed out after 15 minutes without an answer. "
                    "Click Apply on the panel to start again."
                )
                return

            if response.content.strip().lower() in {"cancel", "stop", "quit"}:
                await dm_channel.send("Your KG application has been cancelled.")
                return

            answer = response.content.strip()
            if response.attachments:
                attachment_urls = "\n".join(attachment.url for attachment in response.attachments)
                answer = f"{answer}\n{attachment_urls}".strip()
            answers.append(answer or "No text response provided.")

        submitted = await send_application_for_review(user, guild, answers)
        if submitted:
            await dm_channel.send(
                embed=discord.Embed(
                    title="Application Submitted",
                    description=(
                        "Your KG application has been sent to the staff team for review. "
                        "You will receive a DM when an administrator makes a decision."
                    ),
                    color=discord.Color.green(),
                )
            )
        else:
            await dm_channel.send(
                "Your answers were collected, but I could not access the application review channel. "
                "Please contact a staff member."
            )
    except discord.Forbidden:
        try:
            await interaction.followup.send(
                "I could not DM you. Enable direct messages from server members and try again.",
                ephemeral=True,
            )
        except discord.HTTPException:
            pass
    except discord.HTTPException:
        try:
            await interaction.followup.send(
                "Discord returned an error while starting your application. Please try again.",
                ephemeral=True,
            )
        except discord.HTTPException:
            pass
    finally:
        ACTIVE_APPLICATIONS.discard(user.id)

class KGApplicationView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Apply",
        style=discord.ButtonStyle.success,
        custom_id="kg_application_apply",
    )
    async def apply_button(self, interaction: discord.Interaction, button: Button):
        if not interaction.guild:
            await interaction.response.send_message(
                "Applications must be started from the server panel.",
                ephemeral=True,
            )
            return
        if interaction.user.id in ACTIVE_APPLICATIONS:
            await interaction.response.send_message(
                "You already have an application in progress. Check your DMs.",
                ephemeral=True,
            )
            return

        ACTIVE_APPLICATIONS.add(interaction.user.id)
        await interaction.response.send_message(
            "I am sending the KG application to your DMs.",
            ephemeral=True,
        )
        asyncio.create_task(run_kg_application(interaction.user, interaction.guild, interaction))

def get_review_applicant_id(message: discord.Message):
    if not message or not message.embeds:
        return None
    footer_text = message.embeds[0].footer.text or ""
    match = re.search(r'Applicant ID:\s*(\d+)', footer_text)
    return int(match.group(1)) if match else None

async def process_application_decision(
    interaction: discord.Interaction,
    accepted: bool,
    reason: str = None,
    review_message: discord.Message = None,
):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "Only administrators can review applications.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(ephemeral=True)
    message = review_message or interaction.message
    if not message:
        await interaction.followup.send("The application message could not be found.", ephemeral=True)
        return
    if message.id in DECIDED_APPLICATION_MESSAGES:
        await interaction.followup.send("This application has already been reviewed.", ephemeral=True)
        return

    applicant_id = get_review_applicant_id(message)
    if not applicant_id:
        await interaction.followup.send("The applicant ID is missing from this review.", ephemeral=True)
        return

    applicant = bot.get_user(applicant_id)
    if not applicant:
        try:
            applicant = await bot.fetch_user(applicant_id)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            await interaction.followup.send("The applicant could not be found.", ephemeral=True)
            return

    role_name = None
    if accepted:
        role_assigned, role_result = await assign_application_role(applicant, interaction.guild)
        if not role_assigned:
            await interaction.followup.send(
                f"The application was not finalized: {role_result}",
                ephemeral=True,
            )
            return
        role_name = role_result

    decision = "accepted" if accepted else "rejected"
    if accepted:
        dm_text = "Your KG application has been accepted into the group."
    else:
        dm_text = "Your KG application has been rejected."
    if reason:
        dm_text += f"\n\nReason: {reason}"

    dm_sent = True
    try:
        await applicant.send(dm_text)
    except (discord.Forbidden, discord.HTTPException):
        dm_sent = False

    DECIDED_APPLICATION_MESSAGES.add(message.id)
    review_embed = discord.Embed.from_dict(message.embeds[0].to_dict())
    review_embed.title = f"KG Application {decision.title()}"
    review_embed.description = (
        f"Decision: {decision.title()}\n"
        f"Reviewed by: {interaction.user} ({interaction.user.id})"
    )
    review_embed.color = discord.Color.green() if accepted else discord.Color.red()
    if role_name:
        review_embed.add_field(name="Assigned Role", value=role_name, inline=False)
    if reason:
        review_embed.add_field(name="Reason", value=reason[:1024], inline=False)

    disabled_view = KGApplicationReviewView(disabled=True)
    try:
        await message.edit(embed=review_embed, view=disabled_view)
    except discord.HTTPException:
        await interaction.followup.send(
            "The decision was processed, but the review message could not be updated.",
            ephemeral=True,
        )
        return

    result_text = f"Application {decision}."
    if not dm_sent:
        result_text += " The applicant could not be DMed."
    await interaction.followup.send(result_text, ephemeral=True)

class KGApplicationReasonModal(discord.ui.Modal):
    def __init__(self, accepted: bool, review_message: discord.Message):
        title = "Accept Application With Reason" if accepted else "Reject Application With Reason"
        super().__init__(title=title)
        self.accepted = accepted
        self.review_message = review_message
        self.reason_input = discord.ui.TextInput(
            label="Reason",
            placeholder="Type the reason for this decision",
            style=discord.TextStyle.paragraph,
            required=True,
            max_length=1000,
        )
        self.add_item(self.reason_input)

    async def on_submit(self, interaction: discord.Interaction):
        await process_application_decision(
            interaction,
            accepted=self.accepted,
            reason=self.reason_input.value.strip(),
            review_message=self.review_message,
        )

class KGApplicationReviewView(discord.ui.View):
    def __init__(self, disabled=False):
        super().__init__(timeout=None)
        if disabled:
            for item in self.children:
                item.disabled = True

    async def ensure_admin(self, interaction: discord.Interaction):
        if interaction.user.guild_permissions.administrator:
            return True
        await interaction.response.send_message(
            "Only administrators can review applications.",
            ephemeral=True,
        )
        return False

    @discord.ui.button(
        label="Accept",
        style=discord.ButtonStyle.success,
        custom_id="kg_application_review_accept",
    )
    async def accept_button(self, interaction: discord.Interaction, button: Button):
        await process_application_decision(interaction, accepted=True)

    @discord.ui.button(
        label="Reject",
        style=discord.ButtonStyle.danger,
        custom_id="kg_application_review_reject",
    )
    async def reject_button(self, interaction: discord.Interaction, button: Button):
        await process_application_decision(interaction, accepted=False)

    @discord.ui.button(
        label="Accept with reason",
        style=discord.ButtonStyle.success,
        custom_id="kg_application_review_accept_reason",
    )
    async def accept_reason_button(self, interaction: discord.Interaction, button: Button):
        if await self.ensure_admin(interaction):
            await interaction.response.send_modal(
                KGApplicationReasonModal(accepted=True, review_message=interaction.message)
            )

    @discord.ui.button(
        label="Reject with reason",
        style=discord.ButtonStyle.danger,
        custom_id="kg_application_review_reject_reason",
    )
    async def reject_reason_button(self, interaction: discord.Interaction, button: Button):
        if await self.ensure_admin(interaction):
            await interaction.response.send_modal(
                KGApplicationReasonModal(accepted=False, review_message=interaction.message)
            )

def get_roblox_game_url(option):
    return f"https://www.roblox.com/games/{option['place_id']}"

def get_poll_option_label(option):
    team_size = option.get('team_size')
    return f"{option['name']} ({team_size})" if team_size else option['name']

async def fetch_poll_screenshot_files(options):
    universe_ids = ','.join(str(option['universe_id']) for option in options)
    url = (
        "https://thumbnails.roblox.com/v1/games/multiget/thumbnails"
        f"?universeIds={universe_ids}&countPerUniverse=1&defaults=true"
        "&size=768x432&format=Png&isCircular=false"
    )
    try:
        timeout = aiohttp.ClientTimeout(total=8)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                if response.status != 200:
                    return []
                payload = await response.json()
            screenshot_urls = {}
            for game in payload.get('data', []):
                thumbnails = game.get('thumbnails') or []
                if thumbnails and thumbnails[0].get('imageUrl'):
                    screenshot_urls[str(game['universeId'])] = thumbnails[0]['imageUrl']

            files = []
            for index, option in enumerate(options, 1):
                screenshot_url = screenshot_urls.get(str(option['universe_id']))
                if not screenshot_url:
                    continue
                async with session.get(screenshot_url) as screenshot_response:
                    if screenshot_response.status != 200:
                        continue
                    screenshot_bytes = await screenshot_response.read()
                filename = re.sub(r'[^a-zA-Z0-9_-]+', '_', option['name']).strip('_')
                files.append(
                    discord.File(
                        io.BytesIO(screenshot_bytes),
                        filename=f"{index}_{filename}.png",
                    )
                )
            return files
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return []

def get_poll_option_keys(state):
    if isinstance(state.get('options'), list):
        return [key for key in state['options'] if key]
    return [
        state.get(f'option_{index}')
        for index in range(1, 5)
        if state.get(f'option_{index}')
    ]

def build_roblox_poll_embed(state):
    option_pool = POLL_OPTIONS[state['poll_type']]
    option_keys = get_poll_option_keys(state)
    options = [option_pool[key] for key in option_keys]
    votes = state.setdefault('votes', {})
    vote_counts = [
        sum(1 for vote in votes.values() if vote == index)
        for index in range(1, len(options) + 1)
    ]
    poll_name = 'DT Map Poll' if state['poll_type'] == 'dt' else 'Operational Game Poll'

    poll_embed = discord.Embed(
        title=poll_name,
        description=f"Choose between the {len(options)} options using the numbered buttons below.",
        color=discord.Color.blurple(),
        timestamp=datetime.now(),
    )
    for index, (option, count) in enumerate(zip(options, vote_counts), 1):
        poll_embed.add_field(
            name=f"{index}. {get_poll_option_label(option)}",
            value=(
                f"{option['summary']}\n\n"
                f"Creator: **{option['creator']}**\n"
                f"[Open on Roblox]({get_roblox_game_url(option)})\n"
                f"Votes: **{count}**"
            ),
            inline=True,
        )
    poll_embed.set_footer(
        text=f"Poll data: {state['poll_type']}|{'|'.join(option_keys)}"
    )

    return poll_embed

def restore_poll_from_message(message):
    if not message.embeds:
        return None
    footer_text = message.embeds[0].footer.text or ''
    if not footer_text.startswith('Poll data: '):
        return None
    poll_parts = footer_text.removeprefix('Poll data: ').split('|')
    if len(poll_parts) < 3 or len(poll_parts) > 5:
        return None
    poll_type, *option_keys = poll_parts
    if poll_type not in POLL_OPTIONS:
        return None
    if any(key not in POLL_OPTIONS[poll_type] for key in option_keys):
        return None
    return {
        'poll_type': poll_type,
        'options': option_keys,
        'votes': {},
    }

async def process_roblox_poll_vote(interaction: discord.Interaction, choice):
    message_key = str(interaction.message.id)
    async with POLL_LOCK:
        state = active_polls.get(message_key)
        if not state:
            state = restore_poll_from_message(interaction.message)
            if not state:
                await interaction.response.send_message(
                    "This poll is no longer available.",
                    ephemeral=True,
                )
                return
            active_polls[message_key] = state

        option_count = len(get_poll_option_keys(state))
        if choice < 1 or choice > option_count:
            await interaction.response.send_message(
                "That option is not available in this poll.",
                ephemeral=True,
            )
            return

        state.setdefault('votes', {})[str(interaction.user.id)] = choice
        try:
            save_polls(active_polls)
        except OSError:
            pass

        await interaction.response.edit_message(
            embed=build_roblox_poll_embed(state),
            view=RobloxPollView(option_count=option_count),
        )

class RobloxPollView(discord.ui.View):
    def __init__(self, option_count=4):
        super().__init__(timeout=None)
        for item in self.children:
            if item.label and item.label.isdigit() and int(item.label) > option_count:
                item.disabled = True

    @discord.ui.button(label="1", style=discord.ButtonStyle.primary, custom_id="kg_poll_vote_1")
    async def vote_one(self, interaction: discord.Interaction, button: Button):
        await process_roblox_poll_vote(interaction, 1)

    @discord.ui.button(label="2", style=discord.ButtonStyle.primary, custom_id="kg_poll_vote_2")
    async def vote_two(self, interaction: discord.Interaction, button: Button):
        await process_roblox_poll_vote(interaction, 2)

    @discord.ui.button(label="3", style=discord.ButtonStyle.primary, custom_id="kg_poll_vote_3")
    async def vote_three(self, interaction: discord.Interaction, button: Button):
        await process_roblox_poll_vote(interaction, 3)

    @discord.ui.button(label="4", style=discord.ButtonStyle.primary, custom_id="kg_poll_vote_4")
    async def vote_four(self, interaction: discord.Interaction, button: Button):
        await process_roblox_poll_vote(interaction, 4)

DM_HISTORY_PAGE_SIZE = 5

def build_dm_history_embed(records, page):
    total_pages = max(1, (len(records) + DM_HISTORY_PAGE_SIZE - 1) // DM_HISTORY_PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))
    start = page * DM_HISTORY_PAGE_SIZE
    page_records = records[start:start + DM_HISTORY_PAGE_SIZE]
    embed = discord.Embed(title="KG Direct Message History", color=discord.Color.blurple())

    for record in page_records:
        content = record.get('content') or "No text content."
        attachments = record.get('attachments') or []
        if attachments:
            content += "\nAttachments:\n" + "\n".join(attachments)
        timestamp = record.get('timestamp', 'Unknown time').replace('T', ' ')[:19]
        sender = record.get('username', 'Unknown user')
        user_id = record.get('user_id', 'Unknown ID')
        embed.add_field(
            name=f"{timestamp} | {sender} ({user_id})"[:256],
            value=content[:1024],
            inline=False,
        )

    embed.set_footer(text=f"Page {page + 1}/{total_pages} | {len(records)} messages")
    return embed

class DMHistoryView(discord.ui.View):
    def __init__(self, records):
        super().__init__(timeout=180)
        self.records = records
        self.page = 0
        self.total_pages = max(1, (len(records) + DM_HISTORY_PAGE_SIZE - 1) // DM_HISTORY_PAGE_SIZE)
        self.update_buttons()

    def update_buttons(self):
        self.previous_button.disabled = self.page <= 0
        self.next_button.disabled = self.page >= self.total_pages - 1

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user.guild_permissions.administrator:
            return True
        await interaction.response.send_message(
            "Only administrators can view DM history.",
            ephemeral=True,
        )
        return False

    @discord.ui.button(label="Previous", style=discord.ButtonStyle.secondary)
    async def previous_button(self, interaction: discord.Interaction, button: Button):
        self.page -= 1
        self.update_buttons()
        await interaction.response.edit_message(
            embed=build_dm_history_embed(self.records, self.page),
            view=self,
        )

    @discord.ui.button(label="Next", style=discord.ButtonStyle.secondary)
    async def next_button(self, interaction: discord.Interaction, button: Button):
        self.page += 1
        self.update_buttons()
        await interaction.response.edit_message(
            embed=build_dm_history_embed(self.records, self.page),
            view=self,
        )

LOA_LOCK = asyncio.Lock()
TRAINING_LOCK = asyncio.Lock()

def get_loa_request_id(message):
    if not message or not message.embeds:
        return None
    footer_text = message.embeds[0].footer.text or ''
    match = re.search(r'LOA Request ID:\s*([a-f0-9-]+)', footer_text)
    return match.group(1) if match else None

def get_current_loa(user_id):
    user_id = str(user_id)
    current_time = datetime.now().timestamp()
    matches = []
    changed = False
    for request_id, request in loa_requests.items():
        if str(request.get('user_id')) != user_id:
            continue
        if request.get('status') == 'accepted' and request.get('expires_at'):
            if request['expires_at'] <= current_time:
                request['status'] = 'expired'
                changed = True
                continue
        if request.get('status') in {'pending', 'accepted'}:
            matches.append((request_id, request))
    if changed:
        try:
            save_json_dict(LOA_REQUESTS_FILE, loa_requests)
        except OSError:
            pass
    return max(matches, key=lambda item: item[1].get('created_at', 0)) if matches else None

async def process_loa_decision(interaction, accepted, reason=None, review_message=None):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message(
            "Only administrators can review LOA requests.",
            ephemeral=True,
        )
        return

    await interaction.response.defer(ephemeral=True)
    message = review_message or interaction.message
    request_id = get_loa_request_id(message)
    if not request_id or request_id not in loa_requests:
        await interaction.followup.send("This LOA request could not be found.", ephemeral=True)
        return

    async with LOA_LOCK:
        request = loa_requests[request_id]
        if request.get('status') != 'pending':
            await interaction.followup.send(
                f"This LOA request is already {request.get('status', 'closed')}.",
                ephemeral=True,
            )
            return

        request['status'] = 'accepted' if accepted else 'rejected'
        request['reviewed_by'] = interaction.user.id
        request['reviewed_at'] = datetime.now().timestamp()
        request['review_reason'] = reason
        if accepted:
            request['expires_at'] = request['reviewed_at'] + request['duration_seconds']
        try:
            save_json_dict(LOA_REQUESTS_FILE, loa_requests)
        except OSError:
            pass

    applicant = bot.get_user(request['user_id'])
    if not applicant:
        try:
            applicant = await bot.fetch_user(request['user_id'])
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            applicant = None

    decision = 'accepted' if accepted else 'rejected'
    dm_sent = False
    if applicant:
        dm_text = f"Your LOA request for {request['duration']} has been {decision}."
        if reason:
            dm_text += f"\n\nReason: {reason}"
        try:
            await applicant.send(dm_text)
            dm_sent = True
        except (discord.Forbidden, discord.HTTPException):
            pass

    review_embed = discord.Embed.from_dict(message.embeds[0].to_dict())
    review_embed.title = f"LOA Request {decision.title()}"
    review_embed.color = discord.Color.green() if accepted else discord.Color.red()
    review_embed.add_field(
        name="Reviewed By",
        value=f"{interaction.user} ({interaction.user.id})",
        inline=False,
    )
    if reason:
        review_embed.add_field(name="Decision Reason", value=reason[:1024], inline=False)
    await message.edit(embed=review_embed, view=LOAReviewView(disabled=True))

    result = f"LOA request {decision}."
    if not dm_sent:
        result += " The member could not be DMed."
    await interaction.followup.send(result, ephemeral=True)

class LOAReasonModal(discord.ui.Modal):
    def __init__(self, accepted, review_message):
        super().__init__(title="Accept LOA With Reason" if accepted else "Reject LOA With Reason")
        self.accepted = accepted
        self.review_message = review_message
        self.reason_input = discord.ui.TextInput(
            label="Reason",
            style=discord.TextStyle.paragraph,
            required=True,
            max_length=1000,
        )
        self.add_item(self.reason_input)

    async def on_submit(self, interaction):
        await process_loa_decision(
            interaction,
            accepted=self.accepted,
            reason=self.reason_input.value.strip(),
            review_message=self.review_message,
        )

class LOAReviewView(discord.ui.View):
    def __init__(self, disabled=False):
        super().__init__(timeout=None)
        if disabled:
            for item in self.children:
                item.disabled = True

    async def ensure_admin(self, interaction):
        if interaction.user.guild_permissions.administrator:
            return True
        await interaction.response.send_message(
            "Only administrators can review LOA requests.",
            ephemeral=True,
        )
        return False

    @discord.ui.button(label="Accept", style=discord.ButtonStyle.success, custom_id="kg_loa_accept")
    async def accept(self, interaction, button):
        await process_loa_decision(interaction, accepted=True)

    @discord.ui.button(label="Reject", style=discord.ButtonStyle.danger, custom_id="kg_loa_reject")
    async def reject(self, interaction, button):
        await process_loa_decision(interaction, accepted=False)

    @discord.ui.button(
        label="Accept with reason",
        style=discord.ButtonStyle.success,
        custom_id="kg_loa_accept_reason",
    )
    async def accept_reason(self, interaction, button):
        if await self.ensure_admin(interaction):
            await interaction.response.send_modal(LOAReasonModal(True, interaction.message))

    @discord.ui.button(
        label="Reject with reason",
        style=discord.ButtonStyle.danger,
        custom_id="kg_loa_reject_reason",
    )
    async def reject_reason(self, interaction, button):
        if await self.ensure_admin(interaction):
            await interaction.response.send_modal(LOAReasonModal(False, interaction.message))

def build_training_embed(session):
    attendees = session.get('attendees', {})
    attendee_names = list(attendees.values())
    attendee_text = '\n'.join(f"{index}. {name}" for index, name in enumerate(attendee_names, 1))
    if not attendee_text:
        attendee_text = "No attendees yet."
    elif len(attendee_text) > 1024:
        attendee_text = attendee_text[:1021] + "..."

    status = "Open" if session.get('open') else "Closed"
    embed = discord.Embed(
        title=f"Training Attendance: {session['title']}",
        description=f"Status: **{status}**\nClick Attend to record your attendance.",
        color=discord.Color.green() if session.get('open') else discord.Color.red(),
        timestamp=datetime.fromtimestamp(session['created_at']),
    )
    embed.add_field(name="Host", value=session['host_name'], inline=True)
    embed.add_field(name="Attendance", value=str(len(attendees)), inline=True)
    embed.add_field(name="Members", value=attendee_text, inline=False)
    embed.set_footer(text="Attendance awards 1 training and 10 activity points when closed.")
    return embed

class TrainingAttendanceView(discord.ui.View):
    def __init__(self, disabled=False):
        super().__init__(timeout=None)
        if disabled:
            for item in self.children:
                item.disabled = True

    @discord.ui.button(label="Attend", style=discord.ButtonStyle.success, custom_id="kg_training_attend")
    async def attend(self, interaction, button):
        session_key = str(interaction.message.id)
        async with TRAINING_LOCK:
            session = training_sessions.get(session_key)
            if not session or not session.get('open'):
                await interaction.response.send_message("This training is closed.", ephemeral=True)
                return
            session.setdefault('attendees', {})[str(interaction.user.id)] = str(interaction.user)
            try:
                save_json_dict(TRAINING_SESSIONS_FILE, training_sessions)
            except OSError:
                pass
        await interaction.response.edit_message(embed=build_training_embed(session), view=self)

    @discord.ui.button(label="Withdraw", style=discord.ButtonStyle.secondary, custom_id="kg_training_withdraw")
    async def withdraw(self, interaction, button):
        session_key = str(interaction.message.id)
        async with TRAINING_LOCK:
            session = training_sessions.get(session_key)
            if not session or not session.get('open'):
                await interaction.response.send_message("This training is closed.", ephemeral=True)
                return
            session.setdefault('attendees', {}).pop(str(interaction.user.id), None)
            try:
                save_json_dict(TRAINING_SESSIONS_FILE, training_sessions)
            except OSError:
                pass
        await interaction.response.edit_message(embed=build_training_embed(session), view=self)

    @discord.ui.button(label="Close Training", style=discord.ButtonStyle.danger, custom_id="kg_training_close")
    async def close_training(self, interaction, button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "Only administrators can close training attendance.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)
        session_key = str(interaction.message.id)
        async with TRAINING_LOCK:
            session = training_sessions.get(session_key)
            if not session or not session.get('open'):
                await interaction.followup.send("This training is already closed.", ephemeral=True)
                return
            session['open'] = False
            session['closed_at'] = datetime.now().timestamp()
            session['closed_by'] = interaction.user.id
            for user_id, username in session.get('attendees', {}).items():
                record = activity_data.setdefault(user_id, {
                    'username': username,
                    'training_attendance': 0,
                    'activity_points': 0,
                })
                record['username'] = username
                record['training_attendance'] = record.get('training_attendance', 0) + 1
                record['activity_points'] = record.get('activity_points', 0) + 10
            try:
                save_json_dict(TRAINING_SESSIONS_FILE, training_sessions)
                save_json_dict(ACTIVITY_FILE, activity_data)
            except OSError:
                pass

        await interaction.message.edit(
            embed=build_training_embed(session),
            view=TrainingAttendanceView(disabled=True),
        )
        await interaction.followup.send(
            f"Training closed. Attendance awarded to {len(session.get('attendees', {}))} members.",
            ephemeral=True,
        )

# Events
@bot.event
async def on_ready():
    if not getattr(bot, "kg_application_view_added", False):
        bot.add_view(KGApplicationView())
        bot.add_view(KGApplicationReviewView())
        bot.add_view(RobloxPollView())
        bot.add_view(LOAReviewView())
        bot.add_view(TrainingAttendanceView())
        bot.kg_application_view_added = True
    await bot.tree.sync()
    print(f'{bot.user} is now running')
    print('Slash commands synced')

@bot.event
async def on_member_update(before: discord.Member, after: discord.Member):
    if before.roles != after.roles or before.nick != after.nick:
        await update_nickname_with_roles(after)

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    if isinstance(message.channel, discord.DMChannel):
        record = {
            'timestamp': message.created_at.isoformat(),
            'user_id': message.author.id,
            'username': str(message.author),
            'content': message.content,
            'attachments': [attachment.url for attachment in message.attachments],
        }
        dm_logs.append(record)
        try:
            save_dm_logs(dm_logs)
        except OSError:
            pass

        log_content = message.content or "No text content."
        if message.attachments:
            log_content += "\n\nAttachments:\n" + "\n".join(
                attachment.url for attachment in message.attachments
            )
        dm_embed = discord.Embed(
            title="Direct Message Received",
            description=log_content[:4000],
            color=discord.Color.blurple(),
            timestamp=message.created_at,
        )
        dm_embed.add_field(name="Sender", value=str(message.author), inline=True)
        dm_embed.add_field(name="Discord ID", value=str(message.author.id), inline=True)
        dm_embed.set_footer(text=f"DM Log | Message ID: {message.id}")
        if message.author.display_avatar:
            dm_embed.set_thumbnail(url=message.author.display_avatar.url)

        log_channel = bot.get_channel(DM_LOG_CHANNEL_ID)
        if not log_channel:
            try:
                log_channel = await bot.fetch_channel(DM_LOG_CHANNEL_ID)
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                log_channel = None
        if log_channel:
            try:
                await log_channel.send(
                    embed=dm_embed,
                    allowed_mentions=discord.AllowedMentions.none(),
                )
            except discord.HTTPException:
                pass

    await bot.process_commands(message)

@bot.command(name='dmhistory', aliases=['dms'])
@commands.has_permissions(administrator=True)
async def dmhistory(ctx, user: discord.User = None):
    records = list(reversed(dm_logs))
    if user:
        records = [record for record in records if record.get('user_id') == user.id]
    if not records:
        target = f" from {user}" if user else ""
        await ctx.send(f"No direct messages have been logged{target}.")
        return

    view = DMHistoryView(records)
    await ctx.send(embed=build_dm_history_embed(records, 0), view=view)

# --------------------- STRIKE COMMANDS ---------------------
@bot.command(name='strike')
async def strike(ctx, user: discord.User, *, reason="No reason provided"):
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("You need administrator permissions to give strikes.")
        return
    global strikes
    strikes = load_strikes()
    user_id = str(user.id)
    if user_id == str(ctx.author.id):
        await ctx.send("You cannot strike yourself.")
        return
    if user.id == bot.user.id:
        await ctx.send("You cannot strike the bot.")
        return
    if user_id not in strikes:
        strikes[user_id] = {'username': user.name, 'count': 0, 'history': []}
    strikes[user_id]['count'] += 1
    strikes[user_id]['history'].append({'timestamp': datetime.now().isoformat(), 'given_by': ctx.author.name, 'given_by_id': ctx.author.id, 'reason': reason})
    save_strikes(strikes)
    strike_count = strikes[user_id]['count']
    await log_strike(user, ctx.author, reason, strike_count)

    if strike_count == 1:
        color = discord.Color.yellow()
        warning = "First strike - Warning"
        main_msg = f"{user.mention} has received a strike."
    elif strike_count == 2:
        color = discord.Color.orange()
        warning = "Second strike - Final warning"
        main_msg = f"{user.mention} has received a strike."
    else:
        color = discord.Color.red()
        warning = "Third strike - Further action will be taken"
        main_msg = f"{user.mention} has reached the strike limit."

    embed = discord.Embed(title="Strike Issued", description=main_msg, color=color)
    embed.add_field(name="Total Strikes", value=f"{strike_count}/{MAX_STRIKES}", inline=True)
    embed.add_field(name="Issued By", value=ctx.author.mention, inline=True)
    embed.add_field(name="Reason", value=reason, inline=True)
    embed.add_field(name="Warning Level", value=warning, inline=False)
    embed.set_footer(text=f"User ID: {user.id} | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if user.avatar:
        embed.set_thumbnail(url=user.avatar.url)
    await ctx.send(embed=embed)

    if strike_count >= MAX_STRIKES:
        try:
            dm = discord.Embed(title="Strike limit reached", description=f"You have received {MAX_STRIKES} strikes in {ctx.guild.name}.", color=discord.Color.red())
            dm.add_field(name="Further action", value="Contact an administrator.", inline=False)
            dm.add_field(name="Last strike reason", value=reason, inline=False)
            await user.send(embed=dm)
        except:
            pass

class StrikeView(View):
    def __init__(self, user: discord.User, strikes_data: dict):
        super().__init__(timeout=60)
        self.user = user
        self.strikes_data = strikes_data
        self.user_id = str(user.id)
        self.message = None

    @discord.ui.button(label="Remove 1 Strike", style=discord.ButtonStyle.danger)
    async def remove_strike_button(self, interaction: discord.Interaction, button: Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("You need administrator permissions.", ephemeral=True)
            return
        if self.user_id not in self.strikes_data or self.strikes_data[self.user_id]['count'] == 0:
            await interaction.response.send_message(f"{self.user.mention} has no strikes to remove.", ephemeral=True)
            button.disabled = True
            await interaction.message.edit(view=self)
            return
        self.strikes_data[self.user_id]['count'] -= 1
        if self.strikes_data[self.user_id]['history']:
            self.strikes_data[self.user_id]['history'].pop()
        save_strikes(self.strikes_data)
        new_count = self.strikes_data[self.user_id]['count']
        if new_count >= 3:
            color = discord.Color.red()
        elif new_count == 2:
            color = discord.Color.orange()
        elif new_count == 1:
            color = discord.Color.yellow()
        else:
            color = discord.Color.green()
        embed = discord.Embed(title=f"{self.user.name}'s Strikes", description=f"Total Strikes: {new_count}/{MAX_STRIKES}", color=color)
        if new_count > 0 and self.strikes_data[self.user_id]['history']:
            history_text = ""
            for i, rec in enumerate(self.strikes_data[self.user_id]['history'][-5:], 1):
                ts = rec['timestamp'][:10]
                given_by = rec['given_by']
                reason = rec.get('reason', 'No reason')
                history_text += f"{i}. {ts} (by {given_by}) - {reason}\n"
            embed.add_field(name="Strike History (last 3)", value=history_text, inline=False)
        else:
            embed.add_field(name="Strike History", value="No strikes remaining.", inline=False)
        if new_count == 0:
            button.disabled = True
        await interaction.response.edit_message(embed=embed, view=self)
        await interaction.followup.send(f"Removed 1 strike from {self.user.mention}. Total: {new_count}/{MAX_STRIKES}", ephemeral=True)
        log_channel = bot.get_channel(LOG_CHANNEL_ID)
        if log_channel:
            removal_embed = discord.Embed(title="Strike Removed", description=f"1 strike removed from {self.user.mention}", color=discord.Color.blue(), timestamp=datetime.now())
            removal_embed.add_field(name="User", value=f"{self.user.name} ({self.user.id})", inline=True)
            removal_embed.add_field(name="Removed By", value=interaction.user.mention, inline=True)
            removal_embed.add_field(name="New Total", value=f"{new_count}/{MAX_STRIKES}", inline=True)
            await log_channel.send(embed=removal_embed)

    @discord.ui.button(label="Remove ALL Strikes", style=discord.ButtonStyle.danger)
    async def clear_strikes_button(self, interaction: discord.Interaction, button: Button):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("You need administrator permissions.", ephemeral=True)
            return
        if self.user_id not in self.strikes_data or self.strikes_data[self.user_id]['count'] == 0:
            await interaction.response.send_message(f"{self.user.mention} has no strikes to clear.", ephemeral=True)
            return
        class ConfirmView(View):
            def __init__(self, parent):
                super().__init__(timeout=30)
                self.parent = parent
            @discord.ui.button(label="Yes, Clear All", style=discord.ButtonStyle.danger)
            async def confirm(self, ci: discord.Interaction, cb: Button):
                self.parent.strikes_data[self.parent.user_id]['count'] = 0
                self.parent.strikes_data[self.parent.user_id]['history'] = []
                save_strikes(self.parent.strikes_data)
                embed = discord.Embed(title=f"{self.parent.user.name}'s Strikes", description=f"Total Strikes: 0/{MAX_STRIKES}", color=discord.Color.green())
                embed.add_field(name="Strike History", value="All strikes cleared.", inline=False)
                for child in self.parent.children:
                    child.disabled = True
                await ci.response.edit_message(embed=embed, view=self.parent)
                await ci.followup.send(f"Removed all strikes from {self.parent.user.mention}", ephemeral=True)
                log_channel = bot.get_channel(LOG_CHANNEL_ID)
                if log_channel:
                    clear_embed = discord.Embed(title="All Strikes Cleared", description=f"All strikes cleared for {self.parent.user.mention}", color=discord.Color.purple(), timestamp=datetime.now())
                    clear_embed.add_field(name="User", value=f"{self.parent.user.name} ({self.parent.user.id})", inline=True)
                    clear_embed.add_field(name="Cleared By", value=ci.user.mention, inline=True)
                    await log_channel.send(embed=clear_embed)
            @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
            async def cancel(self, ci: discord.Interaction, cb: Button):
                await ci.response.edit_message(content="Cancelled.", view=None)
        confirm_view = ConfirmView(self)
        await interaction.response.send_message(f"Are you sure you want to remove all strikes from {self.user.mention}? This cannot be undone.", view=confirm_view, ephemeral=True)

    @discord.ui.button(label="Close", style=discord.ButtonStyle.secondary)
    async def close_button(self, interaction: discord.Interaction, button: Button):
        await interaction.message.delete()

    async def on_timeout(self):
        for child in self.children:
            child.disabled = True
        if self.message:
            await self.message.edit(view=self)

@bot.command(name='strikemenu')
async def strikemenu(ctx, user: discord.User):
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("You need administrator permissions to use this menu.")
        return
    user_id = str(user.id)
    strikes_data = load_strikes()
    if user_id not in strikes_data or strikes_data[user_id]['count'] == 0:
        embed = discord.Embed(title=f"{user.name}'s Strikes", description=f"Total Strikes: 0/{MAX_STRIKES}", color=discord.Color.green())
        embed.add_field(name="Strike History", value="No strikes recorded.", inline=False)
        view = StrikeView(user, strikes_data)
        for child in view.children:
            if "Remove" in str(child.label):
                child.disabled = True
        view.message = await ctx.send(embed=embed, view=view)
        return
    strike_count = strikes_data[user_id]['count']
    history = strikes_data[user_id]['history']
    if strike_count >= 3:
        color = discord.Color.red()
    elif strike_count == 2:
        color = discord.Color.orange()
    else:
        color = discord.Color.yellow()
    history_text = ""
    for i, rec in enumerate(history[-5:], 1):
        ts = rec['timestamp'][:10]
        given_by = rec['given_by']
        reason = rec.get('reason', 'No reason')
        history_text += f"{i}. {ts} (by {given_by}) - {reason}\n"
    embed = discord.Embed(title=f"{user.name}'s Strikes", description=f"Total Strikes: {strike_count}/{MAX_STRIKES}", color=color)
    embed.add_field(name="Strike History (last 3)", value=history_text or "No history", inline=False)
    view = StrikeView(user, strikes_data)
    view.message = await ctx.send(embed=embed, view=view)

@bot.command(name='mystrikes')
async def mystrikes(ctx):
    user_id = str(ctx.author.id)
    strikes_data = load_strikes()
    if user_id not in strikes_data or strikes_data[user_id]['count'] == 0:
        embed = discord.Embed(title="Your Strikes", description=f"You have 0/{MAX_STRIKES} strikes.", color=discord.Color.green())
        await ctx.send(embed=embed)
        return
    strike_count = strikes_data[user_id]['count']
    history = strikes_data[user_id]['history']
    if strike_count == 1:
        color = discord.Color.yellow()
        status = "Warning"
    elif strike_count == 2:
        color = discord.Color.orange()
        status = "Final warning"
    else:
        color = discord.Color.red()
        status = "Strike limit reached"
    history_text = ""
    for i, rec in enumerate(history[-5:], 1):
        ts = rec['timestamp'][:10]
        given_by = rec['given_by']
        reason = rec.get('reason', 'No reason')
        history_text += f"{i}. {ts} (by {given_by}) - {reason}\n"
    embed = discord.Embed(title="Your Strikes", description=f"You have {strike_count}/{MAX_STRIKES} strikes.", color=color)
    embed.add_field(name="Status", value=status, inline=False)
    embed.add_field(name="Strike History (last 3)", value=history_text or "No history", inline=False)
    if strike_count >= MAX_STRIKES:
        embed.set_footer(text="Please contact an administrator.")
    await ctx.send(embed=embed)

# --------------------- WARN SYSTEM ---------------------
@bot.command(name='warn')
@commands.has_permissions(administrator=True)
async def warn(ctx, user: discord.User, *, reason="No reason provided"):
    global warnings
    warnings = load_warnings()
    user_id = str(user.id)
    if user_id == str(ctx.author.id):
        await ctx.send("You cannot warn yourself.")
        return
    if user.id == bot.user.id:
        await ctx.send("You cannot warn the bot.")
        return
    if user_id not in warnings:
        warnings[user_id] = {'username': user.name, 'count': 0, 'history': []}
    warnings[user_id]['count'] += 1
    warnings[user_id]['history'].append({
        'timestamp': datetime.now().isoformat(),
        'warned_by': ctx.author.name,
        'warned_by_id': ctx.author.id,
        'reason': reason
    })
    save_warnings(warnings)
    warn_count = warnings[user_id]['count']
    await log_warning(user, ctx.author, reason, warn_count)

    if warn_count == 1:
        color = discord.Color.yellow()
        level = "First warning"
    elif warn_count == 2:
        color = discord.Color.yellow()
        level = "Second warning"
    elif warn_count == 3:
        color = discord.Color.orange()
        level = "Third warning - Final warning"
    else:
        color = discord.Color.red()
        level = "Warning limit reached - Action pending"

    embed = discord.Embed(title="Warning Issued", description=f"{user.mention} has received a warning.", color=color, timestamp=datetime.now())
    embed.add_field(name="Total Warnings", value=f"{warn_count}/{MAX_WARNINGS}", inline=True)
    embed.add_field(name="Issued By", value=ctx.author.mention, inline=True)
    embed.add_field(name="Reason", value=reason, inline=True)
    embed.add_field(name="Warning Level", value=level, inline=False)
    if user.avatar:
        embed.set_thumbnail(url=user.avatar.url)
    await ctx.send(embed=embed)

    if warn_count >= MAX_WARNINGS:
        member = ctx.guild.get_member(user.id)
        if member:
            until = discord.utils.utcnow() + timedelta(hours=1)
            try:
                await member.timeout(until, reason=f"Reached {MAX_WARNINGS} warnings")
                await ctx.send(f"{user.mention} has been automatically timed out for 1 hour due to reaching {MAX_WARNINGS} warnings.")
            except:
                pass

@bot.command(name='warnings')
async def check_warnings(ctx, user: discord.User = None):
    if user is None:
        user = ctx.author
    user_id = str(user.id)
    if user.id != ctx.author.id and not ctx.author.guild_permissions.administrator:
        await ctx.send("You can only check your own warnings.")
        return
    if user_id not in warnings or warnings[user_id]['count'] == 0:
        embed = discord.Embed(title="Warnings", description=f"{user.mention} has 0/{MAX_WARNINGS} warnings.", color=discord.Color.green())
        await ctx.send(embed=embed)
        return
    count = warnings[user_id]['count']
    history = warnings[user_id]['history']
    if count >= MAX_WARNINGS:
        color = discord.Color.red()
        status = "Action pending"
    elif count >= 3:
        color = discord.Color.orange()
        status = "Multiple warnings"
    else:
        color = discord.Color.yellow()
        status = "Warning(s) issued"
    history_text = ""
    for i, rec in enumerate(history[-5:], 1):
        ts = rec['timestamp'][:10]
        warned_by = rec['warned_by']
        reason = rec.get('reason', 'No reason')
        history_text += f"{i}. {ts} (by {warned_by}) - {reason}\n"
    embed = discord.Embed(title=f"{user.name}'s Warnings", description=f"Total: {count}/{MAX_WARNINGS}", color=color)
    embed.add_field(name="Status", value=status, inline=False)
    embed.add_field(name="Warning History (last 5)", value=history_text or "No history", inline=False)
    await ctx.send(embed=embed)

@bot.command(name='clearwarnings')
@commands.has_permissions(administrator=True)
async def clear_warnings(ctx, user: discord.User):
    user_id = str(user.id)
    if user_id not in warnings or warnings[user_id]['count'] == 0:
        await ctx.send(f"{user.mention} has no warnings to clear.")
        return
    old_count = warnings[user_id]['count']
    warnings[user_id]['count'] = 0
    warnings[user_id]['history'] = []
    save_warnings(warnings)
    embed = discord.Embed(title="Warnings Cleared", description=f"Cleared {old_count} warnings for {user.mention}", color=discord.Color.green(), timestamp=datetime.now())
    embed.add_field(name="Cleared By", value=ctx.author.mention, inline=True)
    await ctx.send(embed=embed)
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    if log_channel:
        log_embed = discord.Embed(title="Warnings Cleared", description=f"All warnings cleared for {user.mention}", color=discord.Color.blue(), timestamp=datetime.now())
        log_embed.add_field(name="User", value=f"{user.name} ({user.id})", inline=True)
        log_embed.add_field(name="Cleared By", value=f"{ctx.author.name} ({ctx.author.id})", inline=True)
        log_embed.add_field(name="Warnings Removed", value=str(old_count), inline=True)
        await log_channel.send(embed=log_embed)

@bot.tree.command(name="warn", description="Warn a user")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(user="The user to warn", reason="Reason for the warning")
async def slash_warn(interaction: discord.Interaction, user: discord.User, reason: str = "No reason provided"):
    await interaction.response.defer()
    global warnings
    warnings = load_warnings()
    uid = str(user.id)
    if uid == str(interaction.user.id):
        await interaction.followup.send("You cannot warn yourself.")
        return
    if user.id == bot.user.id:
        await interaction.followup.send("You cannot warn the bot.")
        return
    if uid not in warnings:
        warnings[uid] = {'username': user.name, 'count': 0, 'history': []}
    warnings[uid]['count'] += 1
    warnings[uid]['history'].append({
        'timestamp': datetime.now().isoformat(),
        'warned_by': interaction.user.name,
        'warned_by_id': interaction.user.id,
        'reason': reason
    })
    save_warnings(warnings)
    warn_count = warnings[uid]['count']
    await log_warning(user, interaction.user, reason, warn_count)

    if warn_count == 1:
        color = discord.Color.yellow()
        level = "First warning"
    elif warn_count == 2:
        color = discord.Color.yellow()
        level = "Second warning"
    elif warn_count == 3:
        color = discord.Color.orange()
        level = "Third warning - Final warning"
    else:
        color = discord.Color.red()
        level = "Warning limit reached - Action pending"
    embed = discord.Embed(title="Warning Issued", description=f"{user.mention} has received a warning.", color=color, timestamp=datetime.now())
    embed.add_field(name="Total Warnings", value=f"{warn_count}/{MAX_WARNINGS}", inline=True)
    embed.add_field(name="Issued By", value=interaction.user.mention, inline=True)
    embed.add_field(name="Reason", value=reason, inline=True)
    embed.add_field(name="Warning Level", value=level, inline=False)
    if user.avatar:
        embed.set_thumbnail(url=user.avatar.url)
    await interaction.followup.send(embed=embed)

    if warn_count >= MAX_WARNINGS:
        member = interaction.guild.get_member(user.id)
        if member:
            until = discord.utils.utcnow() + timedelta(hours=1)
            try:
                await member.timeout(until, reason=f"Reached {MAX_WARNINGS} warnings")
                await interaction.followup.send(f"{user.mention} has been automatically timed out for 1 hour.")
            except:
                pass

# --------------------- SENDALL & NICKNAME ---------------------
@bot.tree.command(name="loa", description="Request a leave of absence")
@app_commands.guild_only()
@app_commands.describe(
    duration="Duration such as 1d, 7d, 12h, or 30m",
    reason="Why you need a leave of absence",
)
async def loa_request(interaction: discord.Interaction, duration: str, reason: str):
    duration_seconds = parse_duration(duration)
    if not duration_seconds or duration_seconds > 7776000:
        await interaction.response.send_message(
            "Use a duration such as `1d`, `7d`, or `12h`, up to 90 days.",
            ephemeral=True,
        )
        return
    current_loa = get_current_loa(interaction.user.id)
    if current_loa:
        await interaction.response.send_message(
            f"You already have an LOA request that is {current_loa[1]['status']}.",
            ephemeral=True,
        )
        return

    review_channel = bot.get_channel(LOA_REVIEW_CHANNEL_ID)
    if not review_channel:
        try:
            review_channel = await bot.fetch_channel(LOA_REVIEW_CHANNEL_ID)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            await interaction.response.send_message(
                "The LOA review channel is unavailable. Contact an administrator.",
                ephemeral=True,
            )
            return

    request_id = uuid.uuid4().hex
    _, roblox_username, _ = parse_bloxlink_nickname(interaction.user.display_name)
    roblox_username = roblox_username or 'Not detected'
    kg_rank = get_member_rank_name(interaction.user)
    request = {
        'user_id': interaction.user.id,
        'username': str(interaction.user),
        'roblox_username': roblox_username,
        'kg_rank': kg_rank,
        'duration': duration,
        'duration_seconds': duration_seconds,
        'reason': reason,
        'status': 'pending',
        'created_at': datetime.now().timestamp(),
        'guild_id': interaction.guild.id,
    }
    loa_requests[request_id] = request
    embed = discord.Embed(
        title="LOA Request Pending",
        color=discord.Color.blurple(),
        timestamp=datetime.now(),
    )
    embed.add_field(name="Discord User", value=f"{interaction.user} ({interaction.user.id})", inline=False)
    embed.add_field(name="Roblox User", value=roblox_username, inline=False)
    embed.add_field(name="KG Rank", value=kg_rank, inline=False)
    embed.add_field(name="Duration", value=duration, inline=True)
    embed.add_field(name="Reason", value=reason[:1024], inline=False)
    embed.set_footer(text=f"LOA Request ID: {request_id}")
    message = await review_channel.send(
        embed=embed,
        view=LOAReviewView(),
        allowed_mentions=discord.AllowedMentions.none(),
    )
    request['channel_id'] = review_channel.id
    request['message_id'] = message.id
    try:
        save_json_dict(LOA_REQUESTS_FILE, loa_requests)
    except OSError:
        pass
    await interaction.response.send_message(
        "Your LOA request has been sent to the administrators for review.",
        ephemeral=True,
    )

@bot.tree.command(name="loastatus", description="Check your current LOA status")
@app_commands.guild_only()
async def loa_status(interaction: discord.Interaction):
    current = get_current_loa(interaction.user.id)
    if not current:
        await interaction.response.send_message("You have no pending or active LOA.", ephemeral=True)
        return
    _, request = current
    description = f"Status: **{request['status'].title()}**\nDuration: **{request['duration']}**"
    if request.get('expires_at'):
        description += f"\nExpires: <t:{int(request['expires_at'])}:R>"
    description += f"\nReason: {request['reason']}"
    await interaction.response.send_message(
        embed=discord.Embed(title="Your LOA", description=description, color=discord.Color.blurple()),
        ephemeral=True,
    )

@bot.tree.command(name="loacancel", description="Cancel your pending or active LOA")
@app_commands.guild_only()
async def loa_cancel(interaction: discord.Interaction):
    current = get_current_loa(interaction.user.id)
    if not current:
        await interaction.response.send_message("You have no pending or active LOA.", ephemeral=True)
        return
    request_id, request = current
    request['status'] = 'cancelled'
    request['cancelled_at'] = datetime.now().timestamp()
    try:
        save_json_dict(LOA_REQUESTS_FILE, loa_requests)
    except OSError:
        pass

    channel = bot.get_channel(request.get('channel_id'))
    if channel and request.get('message_id'):
        try:
            message = await channel.fetch_message(request['message_id'])
            if message.embeds:
                embed = discord.Embed.from_dict(message.embeds[0].to_dict())
                embed.title = "LOA Request Cancelled"
                embed.color = discord.Color.dark_grey()
                await message.edit(embed=embed, view=LOAReviewView(disabled=True))
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            pass
    await interaction.response.send_message("Your LOA has been cancelled.", ephemeral=True)

@bot.tree.command(name="training-start", description="Start a training attendance panel")
@app_commands.guild_only()
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(title="Name of the training", channel="Optional channel for the panel")
async def training_start(
    interaction: discord.Interaction,
    title: str,
    channel: discord.TextChannel = None,
):
    target_channel = channel or interaction.channel
    session = {
        'title': title,
        'host_id': interaction.user.id,
        'host_name': str(interaction.user),
        'created_at': datetime.now().timestamp(),
        'open': True,
        'attendees': {},
        'guild_id': interaction.guild.id,
        'channel_id': target_channel.id,
    }
    try:
        message = await target_channel.send(
            embed=build_training_embed(session),
            view=TrainingAttendanceView(),
        )
    except (discord.Forbidden, discord.HTTPException):
        await interaction.response.send_message(
            "I cannot post the training panel in that channel.",
            ephemeral=True,
        )
        return
    session['message_id'] = message.id
    training_sessions[str(message.id)] = session
    try:
        save_json_dict(TRAINING_SESSIONS_FILE, training_sessions)
    except OSError:
        pass
    await interaction.response.send_message(
        f"Training attendance started in {target_channel.mention}.",
        ephemeral=True,
    )

def build_leaderboard(metric, title, label):
    ranked = sorted(
        activity_data.items(),
        key=lambda item: item[1].get(metric, 0),
        reverse=True,
    )
    ranked = [item for item in ranked if item[1].get(metric, 0) > 0][:20]
    if ranked:
        description = '\n'.join(
            f"**{index}.** {record.get('username', user_id)} - "
            f"**{record.get(metric, 0)} {label}**"
            for index, (user_id, record) in enumerate(ranked, 1)
        )
    else:
        description = "No activity has been recorded yet."
    return discord.Embed(title=title, description=description, color=discord.Color.gold())

@bot.tree.command(name="leaderboard", description="Show the training attendance leaderboard")
@app_commands.guild_only()
async def attendance_leaderboard(interaction: discord.Interaction):
    await interaction.response.send_message(
        embed=build_leaderboard('training_attendance', 'Training Attendance Leaderboard', 'trainings')
    )

@bot.tree.command(name="activityleaderboard", description="Show the activity points leaderboard")
@app_commands.guild_only()
async def activity_leaderboard(interaction: discord.Interaction):
    await interaction.response.send_message(
        embed=build_leaderboard('activity_points', 'Activity Leaderboard', 'points')
    )

def get_member_rank_name(member):
    role_names = {
        clean_role_name(role.name): role
        for role in member.roles
        if not is_divider_role(role.name)
    }
    matching = [
        (role_name, role_names[clean_role_name(role_name)])
        for role_name in ROLE_PRIORITY_ORDER
        if clean_role_name(role_name) in role_names
    ]
    return max(matching, key=lambda item: item[1].position)[0] if matching else 'Unranked'

@bot.tree.command(name="roster", description="Show the KG roster grouped by highest rank")
@app_commands.guild_only()
async def roster(interaction: discord.Interaction):
    grouped_members = {}
    for member in interaction.guild.members:
        if member.bot:
            continue
        rank_name = get_member_rank_name(member)
        grouped_members.setdefault(rank_name, []).append(member.display_name)

    rank_order = [*ROLE_PRIORITY_ORDER, 'Unranked']
    embed = discord.Embed(title="KG Roster", color=discord.Color.blurple())
    total_members = 0
    for rank_name in rank_order:
        names = sorted(grouped_members.get(rank_name, []), key=str.lower)
        if not names:
            continue
        total_members += len(names)
        value = '\n'.join(names)
        if len(value) > 1024:
            value = value[:1021] + "..."
        embed.add_field(name=f"{rank_name} ({len(names)})", value=value, inline=False)
    embed.description = f"Total members: **{total_members}**"
    await interaction.response.send_message(
        embed=embed,
        allowed_mentions=discord.AllowedMentions.none(),
    )

def normalize_alliance_search(value):
    return re.sub(r'[^a-z0-9]', '', value.casefold())

def find_alliance(group_name):
    wanted = normalize_alliance_search(group_name)
    if not wanted:
        return None
    for record in ALLIANCE_DATABASE:
        search_names = [record['name'], *record.get('aliases', [])]
        if any(wanted == normalize_alliance_search(name) for name in search_names):
            return record
    return None

def build_alliance_overview_embed():
    embed = discord.Embed(
        title='KG Alliance Database',
        description='Current diplomatic relationships recorded by KG.',
        color=discord.Color.blurple(),
    )
    for status in ('Allied', 'Neutral', 'Opposition', 'Disbanded'):
        records = [record for record in ALLIANCE_DATABASE if record['status'] == status]
        names = '\n'.join(f"• {record['name']}" for record in records)
        embed.add_field(name=f'{status} ({len(records)})', value=names or 'None', inline=False)
    embed.set_footer(text='Source: KG Syndicate Trello, with current KG corrections')
    return embed

def build_alliance_detail_embed(record):
    status_colors = {
        'Allied': discord.Color.green(),
        'Neutral': discord.Color.gold(),
        'Opposition': discord.Color.red(),
        'Disbanded': discord.Color.dark_grey(),
    }
    embed = discord.Embed(
        title=record['name'],
        color=status_colors.get(record['status'], discord.Color.blurple()),
    )
    embed.add_field(name='Relationship', value=record['status'], inline=False)
    embed.add_field(name='Roblox Group', value=f"[Open group]({record['roblox_url']})", inline=True)
    embed.add_field(name='Group Leader', value=f"[Open profile]({record['leader_url']})", inline=True)
    embed.add_field(name='Trello Record', value=f"[Open card]({record['trello_url']})", inline=True)
    if record.get('note'):
        embed.add_field(name='Notes', value=record['note'], inline=False)
    embed.set_footer(text='KG Alliance Database')
    return embed

@bot.tree.command(name='alliances', description="View KG's alliance and opposition database")
@app_commands.guild_only()
@app_commands.describe(group='Optional group to look up')
async def alliances(interaction: discord.Interaction, group: str = None):
    if not group:
        await interaction.response.send_message(embed=build_alliance_overview_embed())
        return

    record = find_alliance(group)
    if not record:
        await interaction.response.send_message(
            'That group is not in the alliance database. Select a group from autocomplete.',
            ephemeral=True,
        )
        return
    await interaction.response.send_message(embed=build_alliance_detail_embed(record))

@alliances.autocomplete('group')
async def alliances_autocomplete(interaction: discord.Interaction, current: str):
    wanted = normalize_alliance_search(current)
    matches = []
    for record in ALLIANCE_DATABASE:
        search_names = [record['name'], *record.get('aliases', [])]
        if not wanted or any(wanted in normalize_alliance_search(name) for name in search_names):
            matches.append(app_commands.Choice(name=record['name'], value=record['name']))
    return matches[:25]

@bot.tree.command(name="poll", description="Create a DT map or operational game poll")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.choices(
    poll_type=[
        app_commands.Choice(name="DT", value="dt"),
        app_commands.Choice(name="Operational Game", value="operational"),
    ]
)
@app_commands.describe(
    poll_type="Choose DT maps or operational games",
    option_1="First map or game",
    option_2="Second map or game",
    option_3="Optional third map or game",
    option_4="Optional fourth map or game",
)
async def roblox_poll(
    interaction: discord.Interaction,
    poll_type: app_commands.Choice[str],
    option_1: str,
    option_2: str,
    option_3: str = None,
    option_4: str = None,
):
    selected_type = poll_type.value
    option_pool = POLL_OPTIONS[selected_type]
    selected_keys = [key for key in (option_1, option_2, option_3, option_4) if key]
    if any(key not in option_pool for key in selected_keys):
        await interaction.response.send_message(
            "Select every option from the autocomplete list for the chosen poll type.",
            ephemeral=True,
        )
        return
    if len(set(selected_keys)) != len(selected_keys):
        await interaction.response.send_message(
            "Every poll option must be different.",
            ephemeral=True,
        )
        return

    state = {
        'poll_type': selected_type,
        'options': selected_keys,
        'votes': {},
        'created_by': interaction.user.id,
    }
    selected_options = [option_pool[key] for key in selected_keys]
    await interaction.response.defer()
    screenshot_files = await fetch_poll_screenshot_files(selected_options)
    send_kwargs = {
        'embed': build_roblox_poll_embed(state),
        'view': RobloxPollView(option_count=len(selected_keys)),
        'wait': True,
    }
    if screenshot_files:
        send_kwargs['files'] = screenshot_files
    message = await interaction.followup.send(**send_kwargs)
    active_polls[str(message.id)] = state
    try:
        save_polls(active_polls)
    except OSError:
        pass

def get_poll_autocomplete_choices(interaction: discord.Interaction, current: str):
    selected_type = getattr(interaction.namespace, 'poll_type', None)
    if isinstance(selected_type, app_commands.Choice):
        selected_type = selected_type.value
    option_pool = POLL_OPTIONS.get(selected_type, {})
    current = current.lower()
    return [
        app_commands.Choice(name=get_poll_option_label(option), value=key)
        for key, option in option_pool.items()
        if current in get_poll_option_label(option).lower()
    ][:25]

@roblox_poll.autocomplete('option_1')
async def poll_option_1_autocomplete(interaction: discord.Interaction, current: str):
    return get_poll_autocomplete_choices(interaction, current)

@roblox_poll.autocomplete('option_2')
async def poll_option_2_autocomplete(interaction: discord.Interaction, current: str):
    return get_poll_autocomplete_choices(interaction, current)

@roblox_poll.autocomplete('option_3')
async def poll_option_3_autocomplete(interaction: discord.Interaction, current: str):
    return get_poll_autocomplete_choices(interaction, current)

@roblox_poll.autocomplete('option_4')
async def poll_option_4_autocomplete(interaction: discord.Interaction, current: str):
    return get_poll_autocomplete_choices(interaction, current)

@bot.tree.command(name="application", description="Post the KG application panel")
@app_commands.checks.has_permissions(administrator=True)
@app_commands.describe(channel="Channel where the KG application panel should be posted")
async def application_panel(interaction: discord.Interaction, channel: discord.TextChannel):
    panel_embed = discord.Embed(
        title="THE KG APPLICATION",
        description="Click **Apply** below to begin your application in DMs.",
        color=discord.Color.green(),
    )
    try:
        await channel.send(embed=panel_embed, view=KGApplicationView())
    except discord.Forbidden:
        await interaction.response.send_message(
            f"I cannot send messages in {channel.mention}.",
            ephemeral=True,
        )
        return
    except discord.HTTPException:
        await interaction.response.send_message(
            "Discord returned an error while posting the application panel.",
            ephemeral=True,
        )
        return

    await interaction.response.send_message(
        f"Application panel posted in {channel.mention}.",
        ephemeral=True,
    )

@bot.command(name='sendall')
async def sendall(ctx, *, message):
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("You need administrator permissions.")
        return
    guild = ctx.guild
    kg_role = guild.get_role(KG_ROLE_ID)
    if not kg_role:
        await ctx.send(f"Role with ID {KG_ROLE_ID} not found.")
        return
    members_with_role = kg_role.members
    sent = 0
    failed = 0
    for member in members_with_role:
        if member.bot:
            continue
        try:
            await member.send(message)
            sent += 1
        except:
            failed += 1
    await ctx.send(f"Sent to {sent} members. Failed: {failed}")

@bot.command(name='updatenick')
@commands.has_permissions(administrator=True)
async def updatenick(ctx, member: discord.Member = None):
    if member is None:
        member = ctx.author
    await update_nickname_with_roles(member)
    await ctx.send(f"Updated nickname for {member.mention}")

@bot.command(name='updateallnicks')
@commands.has_permissions(administrator=True)
async def updateallnicks(ctx):
    await ctx.send("Updating all members' nicknames...")
    guild = ctx.guild
    updated = 0
    for member in guild.members:
        if member.bot:
            continue
        if not get_member_role_shortform(member):
            continue
        try:
            await update_nickname_with_roles(member)
            updated += 1
        except:
            pass
        await asyncio.sleep(0.3)
    await ctx.send(f"Updated {updated} members.")

@bot.command(name='fixmute')
@commands.has_permissions(administrator=True)
async def fix_mute_role(ctx):
    muted_role = discord.utils.get(ctx.guild.roles, name="Muted")
    if not muted_role:
        await ctx.send("Muted role not found. Use `/mute` first to create it.")
        return
    await ctx.send("Fixing Muted role permissions for all channels...")
    count = 0
    for channel in ctx.guild.channels:
        try:
            await channel.set_permissions(muted_role, send_messages=False, add_reactions=False, speak=False, connect=False)
            count += 1
        except:
            pass
        await asyncio.sleep(0.1)
    await ctx.send(f"Fixed permissions for {count} channels.")

@bot.command(name='sync')
@commands.has_permissions(administrator=True)
async def sync_commands(ctx):
    await bot.tree.sync()
    await ctx.send("Slash commands synced.")

# --------------------- SLASH COMMANDS (ban, unban, kick, mute, unmute, timeout) ---------------------
@bot.tree.command(name="ban", description="Ban a user from the server")
@app_commands.checks.has_permissions(ban_members=True)
@app_commands.describe(user="The user to ban", reason="Reason for the ban", duration="How long - 1d, 12h, 30m")
async def slash_ban(interaction: discord.Interaction, user: discord.User, reason: str = "No reason provided", duration: str = None):
    await interaction.response.defer()
    dur_sec = parse_duration(duration) if duration else None
    dur_text = format_duration(dur_sec) if dur_sec else "Permanent"
    embed = discord.Embed(title="User Banned", color=discord.Color.red(), timestamp=datetime.now())
    embed.add_field(name="User", value=f"{user.mention}\n`{user.name}`", inline=True)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    embed.add_field(name="Duration", value=dur_text, inline=True)
    embed.add_field(name="Reason", value=reason, inline=False)
    if user.avatar:
        embed.set_thumbnail(url=user.avatar.url)
    try:
        dm = discord.Embed(title=f"You have been banned from {interaction.guild.name}", color=discord.Color.red())
        dm.add_field(name="Reason", value=reason, inline=False)
        dm.add_field(name="Duration", value=dur_text, inline=False)
        await user.send(embed=dm)
    except:
        pass
    try:
        await interaction.guild.ban(user, reason=f"{reason} (by {interaction.user})")
        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(embed=discord.Embed(title="Ban Failed", description=str(e), color=discord.Color.red()))

@bot.tree.command(name="unban", description="Unban a user from the server")
@app_commands.checks.has_permissions(ban_members=True)
@app_commands.describe(user_id="The user ID to unban", reason="Reason for the unban")
async def slash_unban(interaction: discord.Interaction, user_id: str, reason: str = "No reason provided"):
    await interaction.response.defer()
    try:
        user = await bot.fetch_user(int(user_id))
        await interaction.guild.unban(user, reason=f"{reason} (by {interaction.user})")
        embed = discord.Embed(title="User Unbanned", description=f"{user.mention} has been unbanned.", color=discord.Color.green(), timestamp=datetime.now())
        embed.add_field(name="User", value=f"{user.name} ({user_id})", inline=True)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
        embed.add_field(name="Reason", value=reason, inline=False)
        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(embed=discord.Embed(title="Unban Failed", description=str(e), color=discord.Color.red()))

@bot.tree.command(name="kick", description="Kick a user from the server")
@app_commands.checks.has_permissions(kick_members=True)
@app_commands.describe(user="The user to kick", reason="Reason for the kick")
async def slash_kick(interaction: discord.Interaction, user: discord.User, reason: str = "No reason provided"):
    await interaction.response.defer()
    member = interaction.guild.get_member(user.id)
    if not member:
        await interaction.followup.send(embed=discord.Embed(title="Kick Failed", description="User not in server.", color=discord.Color.red()))
        return
    embed = discord.Embed(title="User Kicked", color=discord.Color.orange(), timestamp=datetime.now())
    embed.add_field(name="User", value=f"{user.mention}\n`{user.name}`", inline=True)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    embed.add_field(name="Reason", value=reason, inline=False)
    if user.avatar:
        embed.set_thumbnail(url=user.avatar.url)
    try:
        dm = discord.Embed(title=f"You have been kicked from {interaction.guild.name}", color=discord.Color.orange())
        dm.add_field(name="Reason", value=reason, inline=False)
        await user.send(embed=dm)
    except:
        pass
    try:
        await member.kick(reason=f"{reason} (by {interaction.user})")
        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(embed=discord.Embed(title="Kick Failed", description=str(e), color=discord.Color.red()))

@bot.tree.command(name="mute", description="Mute a user (assigns Muted role)")
@app_commands.checks.has_permissions(manage_roles=True)
@app_commands.describe(user="The user to mute", reason="Reason for the mute", duration="How long - 1d, 12h, 30m, 10m, 60s")
async def slash_mute(interaction: discord.Interaction, user: discord.User, reason: str = "No reason provided", duration: str = "1h"):
    await interaction.response.defer()
    member = interaction.guild.get_member(user.id)
    if not member:
        await interaction.followup.send(embed=discord.Embed(title="Mute Failed", description="User not in server.", color=discord.Color.red()))
        return
    dur_sec = parse_duration(duration)
    if not dur_sec:
        await interaction.followup.send(embed=discord.Embed(title="Invalid Duration", description="Use format: 1d, 12h, 30m, 60s", color=discord.Color.red()))
        return
    dur_text = format_duration(dur_sec)
    muted_role = discord.utils.get(interaction.guild.roles, name="Muted")
    if not muted_role:
        try:
            muted_role = await interaction.guild.create_role(name="Muted")
            for channel in interaction.guild.channels:
                try:
                    await channel.set_permissions(muted_role, send_messages=False, add_reactions=False, speak=False, connect=False)
                except:
                    pass
        except Exception as e:
            await interaction.followup.send(embed=discord.Embed(title="Failed to create Muted role", description=str(e), color=discord.Color.red()))
            return
    bot_member = interaction.guild.get_member(bot.user.id)
    if bot_member and muted_role.position >= bot_member.top_role.position:
        await interaction.followup.send(embed=discord.Embed(title="Bot role too low", description="Move the bot's role above the Muted role.", color=discord.Color.red()))
        return
    embed = discord.Embed(title="User Muted", color=discord.Color.yellow(), timestamp=datetime.now())
    embed.add_field(name="User", value=f"{user.mention}\n`{user.name}`", inline=True)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    embed.add_field(name="Duration", value=dur_text, inline=True)
    embed.add_field(name="Reason", value=reason, inline=False)
    if user.avatar:
        embed.set_thumbnail(url=user.avatar.url)
    try:
        dm = discord.Embed(title=f"You have been muted in {interaction.guild.name}", color=discord.Color.yellow())
        dm.add_field(name="Duration", value=dur_text, inline=False)
        dm.add_field(name="Reason", value=reason, inline=False)
        await user.send(embed=dm)
    except:
        pass
    try:
        await member.add_roles(muted_role, reason=f"Muted: {reason}")
        await interaction.followup.send(embed=embed)
        async def auto_unmute():
            await asyncio.sleep(dur_sec)
            if muted_role in member.roles:
                await member.remove_roles(muted_role, reason="Mute duration expired")
        asyncio.create_task(auto_unmute())
    except Exception as e:
        await interaction.followup.send(embed=discord.Embed(title="Mute Failed", description=str(e), color=discord.Color.red()))

@bot.tree.command(name="unmute", description="Unmute a user (remove Muted role)")
@app_commands.checks.has_permissions(manage_roles=True)
@app_commands.describe(user="The user to unmute", reason="Reason for the unmute")
async def slash_unmute(interaction: discord.Interaction, user: discord.User, reason: str = "No reason provided"):
    await interaction.response.defer()
    member = interaction.guild.get_member(user.id)
    if not member:
        await interaction.followup.send(embed=discord.Embed(title="Unmute Failed", description="User not in server.", color=discord.Color.red()))
        return
    muted_role = discord.utils.get(interaction.guild.roles, name="Muted")
    if not muted_role or muted_role not in member.roles:
        await interaction.followup.send(embed=discord.Embed(title="Not Muted", description=f"{user.mention} is not muted.", color=discord.Color.blue()))
        return
    try:
        await member.remove_roles(muted_role, reason=f"Unmuted: {reason}")
        embed = discord.Embed(title="User Unmuted", color=discord.Color.green(), timestamp=datetime.now())
        embed.add_field(name="User", value=f"{user.mention}\n`{user.name}`", inline=True)
        embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
        embed.add_field(name="Reason", value=reason, inline=False)
        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(embed=discord.Embed(title="Unmute Failed", description=str(e), color=discord.Color.red()))

@bot.tree.command(name="timeout", description="Timeout a user (Discord native timeout)")
@app_commands.checks.has_permissions(moderate_members=True)
@app_commands.describe(user="The user to timeout", reason="Reason for the timeout", duration="How long - 1d, 12h, 30m, 10m, 60s")
async def slash_timeout(interaction: discord.Interaction, user: discord.User, reason: str = "No reason provided", duration: str = "10m"):
    await interaction.response.defer()
    member = interaction.guild.get_member(user.id)
    if not member:
        await interaction.followup.send(embed=discord.Embed(title="Timeout Failed", description="User not in server.", color=discord.Color.red()))
        return
    dur_sec = parse_duration(duration)
    if not dur_sec:
        await interaction.followup.send(embed=discord.Embed(title="Invalid Duration", description="Use format: 1d, 12h, 30m, 60s", color=discord.Color.red()))
        return
    if dur_sec > 2419200:
        dur_sec = 2419200
    dur_text = format_duration(dur_sec)
    until = discord.utils.utcnow() + timedelta(seconds=dur_sec)
    embed = discord.Embed(title="User Timed Out", color=discord.Color.orange(), timestamp=datetime.now())
    embed.add_field(name="User", value=f"{user.mention}\n`{user.name}`", inline=True)
    embed.add_field(name="Moderator", value=interaction.user.mention, inline=True)
    embed.add_field(name="Duration", value=dur_text, inline=True)
    embed.add_field(name="Expires", value=f"<t:{int(until.timestamp())}:R>", inline=True)
    embed.add_field(name="Reason", value=reason, inline=False)
    if user.avatar:
        embed.set_thumbnail(url=user.avatar.url)
    try:
        dm = discord.Embed(title=f"You have been timed out in {interaction.guild.name}", color=discord.Color.orange())
        dm.add_field(name="Duration", value=dur_text, inline=False)
        dm.add_field(name="Expires", value=f"<t:{int(until.timestamp())}:R>", inline=False)
        dm.add_field(name="Reason", value=reason, inline=False)
        await user.send(embed=dm)
    except:
        pass
    try:
        await member.timeout(until, reason=f"{reason} (by {interaction.user})")
        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(embed=discord.Embed(title="Timeout Failed", description=str(e), color=discord.Color.red()))

# Run the bot
bot.run(os.getenv('DISCORD_TOKEN'))
