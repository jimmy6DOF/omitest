"""
JSON processing functions to replace jq filters.
These functions replicate the exact logic from stripper.jq, stripper_seavoice.jq,
and inline GitHub filters.
"""

def process_channel_json(data):
    """
    Replaces stripper.jq
    Processes standard channel JSON and extracts relevant fields.
    """
    processed = {
        "guild": {
            "id": data.get("guild", {}).get("id"),
            "name": data.get("guild", {}).get("name"),
            "iconUrl": data.get("guild", {}).get("iconUrl")
        },
        "channel": {
            "id": data.get("channel", {}).get("id"),
            "type": data.get("channel", {}).get("type"),
            "categoryId": data.get("channel", {}).get("categoryId"),
            "category": data.get("channel", {}).get("category"),
            "name": data.get("channel", {}).get("name"),
            "topic": data.get("channel", {}).get("topic")
        },
        "dateRange": data.get("dateRange"),
        "exportedAt": data.get("exportedAt"),
        "messages": [],
        "messageCount": data.get("messageCount", 0)
    }
    
    # Process messages
    for msg in data.get("messages", []):
        processed_msg = {
            "id": msg.get("id"),
            "type": msg.get("type"),
            "timestamp": msg.get("timestamp"),
            "timestampEdited": msg.get("timestampEdited"),
            "content": msg.get("content"),
            "author": {
                "id": msg.get("author", {}).get("id"),
                "name": msg.get("author", {}).get("name"),
                "nickname": msg.get("author", {}).get("nickname")
            },
            "attachments": msg.get("attachments", []),
            "embeds": msg.get("embeds", []),
            "mentions": [
                {
                    "id": mention.get("id"),
                    "name": mention.get("name"),
                    "nickname": mention.get("nickname")
                }
                for mention in msg.get("mentions", [])
            ],
            "reference": {
                "messageId": msg.get("reference", {}).get("messageId"),
                "channelId": msg.get("reference", {}).get("channelId"),
                "guildId": msg.get("reference", {}).get("guildId")
            }
        }
        processed["messages"].append(processed_msg)
    
    return processed


def process_seavoice_json(data):
    """
    Replaces stripper_seavoice.jq
    Processes voice channel JSON with minimal fields.
    """
    processed = {
        "guild": {
            "id": data.get("guild", {}).get("id"),
            "name": data.get("guild", {}).get("name"),
            "iconUrl": data.get("guild", {}).get("iconUrl")
        },
        "channel": {
            "id": data.get("channel", {}).get("id"),
            "type": data.get("channel", {}).get("type"),
            "categoryId": data.get("channel", {}).get("categoryId"),
            "category": data.get("channel", {}).get("category"),
            "name": data.get("channel", {}).get("name"),
            "topic": data.get("channel", {}).get("topic")
        },
        "dateRange": data.get("dateRange"),
        "exportedAt": data.get("exportedAt"),
        "messages": [],
        "messageCount": data.get("messageCount", 0)
    }
    
    # Process messages with only timestamp and content
    for msg in data.get("messages", []):
        processed_msg = {
            "timestamp": msg.get("timestamp"),
            "content": msg.get("content")
        }
        processed["messages"].append(processed_msg)
    
    return processed


def process_github_json(data):
    """
    Replaces inline GitHub jq filter
    Extracts channel names from GitHub embed titles and counts them.
    """
    import re
    
    channel_list = []
    
    # Extract channel names from embed titles
    for msg in data.get("messages", []):
        embeds = msg.get("embeds", [])
        for embed in embeds:
            title = embed.get("title")
            if title and isinstance(title, str):
                # Match pattern: [channel-name]
                match = re.search(r'\[([^\]]+)\]', title)
                if match:
                    channel_name = match.group(1)
                    if channel_name:
                        channel_list.append(channel_name)
    
    # Group by channel name and count
    from collections import Counter
    channel_counts = Counter(channel_list)
    
    # Convert to list of dicts
    result = [
        {"channel": channel, "count": count}
        for channel, count in channel_counts.items()
    ]
    
    return result


def process_joined_text(data):
    """
    Processes join messages and extracts user information.
    Returns list of formatted strings.
    """
    users = []
    
    for msg in data.get("messages", []):
        author = msg.get("author", {})
        nickname = author.get("nickname", "")
        name = author.get("name", "")
        
        if nickname or name:
            users.append(f"{nickname} ({name})")
    
    return users
