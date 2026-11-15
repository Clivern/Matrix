def get_current_weather(args):
    city = args["city"]
    return {
        "ok": True,
        "tool": "get_current_weather",
        "city": city,
        "temperature_c": 18,
        "condition": "partly cloudy",
        "humidity": 62,
    }


def get_forecast(args):
    city = args["city"]
    days = args.get("days", 3)
    return {
        "ok": True,
        "tool": "get_forecast",
        "city": city,
        "days": [
            {"day": i + 1, "high_c": 20 - i, "low_c": 11 - i, "condition": "sunny"}
            for i in range(days)
        ],
    }


def get_air_quality(args):
    city = args["city"]
    return {
        "ok": True,
        "tool": "get_air_quality",
        "city": city,
        "aqi": 42,
        "category": "good",
    }


def get_weather_alerts(args):
    city = args["city"]
    return {
        "ok": True,
        "tool": "get_weather_alerts",
        "city": city,
        "alerts": [],
        "summary": f"No active weather alerts for {city}.",
    }


TOOLS = [
    {
        "name": "get_current_weather",
        "description": "Get the current weather for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, such as Berlin"},
            },
            "required": ["city"],
        },
        "function": get_current_weather,
    },
    {
        "name": "get_forecast",
        "description": "Get a multi-day weather forecast for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, such as Berlin"},
                "days": {"type": "integer", "description": "Number of days to forecast"},
            },
            "required": ["city"],
        },
        "function": get_forecast,
    },
    {
        "name": "get_air_quality",
        "description": "Get the air quality index for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, such as Berlin"},
            },
            "required": ["city"],
        },
        "function": get_air_quality,
    },
    {
        "name": "get_weather_alerts",
        "description": "Get active weather alerts and warnings for a city.",
        "input_schema": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "City name, such as Berlin"},
            },
            "required": ["city"],
        },
        "function": get_weather_alerts,
    },
    # ...hundreds or thousands more
]


def tool_text(tool):
    props = tool["input_schema"].get("properties", {})
    args = "; ".join(f"{k}: {v.get('description', '')}" for k, v in props.items())
    return f"{tool['name']}: {tool['description']} Arguments: {args}"


def call_tool(tool_name, input_data):
    tool = next((t for t in TOOLS if t["name"] == tool_name), None)
    if not tool:
        raise ValueError(f"Tool {tool_name} not found")
    return tool["function"](input_data)
