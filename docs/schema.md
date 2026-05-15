# Intent schema

This is the contract every part of the pipeline depends on. Change carefully.

## Output format

Every prediction is a JSON object of this shape:

```json
{
  "intent": "<one of the 7 intents below>",
  "slots": { ... intent-specific keys, all optional ... },
  "confidence": "high" | "low"
}
```

`confidence` is the model's self-assessment. `low` is used when the model thinks it recognized the intent but is missing required slot information, or when the command is ambiguous.

## Intents

### `set_climate`

Adjust HVAC. Either an absolute target or a relative direction.

| Slot | Type | Example |
|---|---|---|
| `temperature` | number | `22` |
| `unit` | `"celsius"` \| `"fahrenheit"` | `"celsius"` |
| `zone` | `"driver"` \| `"passenger"` \| `"rear"` \| `"all"` | `"driver"` |
| `direction` | `"up"` \| `"down"` | `"up"` |
| `fan_speed` | integer 0–5 | `3` |

Examples:
- `"set the temperature to 22"` → `{intent: set_climate, slots: {temperature: 22, unit: celsius}}`
- `"make it warmer"` → `{intent: set_climate, slots: {direction: up}}`
- `"turn the AC off"` → `{intent: set_climate, slots: {fan_speed: 0}}`

### `navigate_to`

Set a navigation destination.

| Slot | Type | Example |
|---|---|---|
| `destination` | string | `"Liseberg"` |
| `waypoint` | string | `"a gas station"` |
| `avoid` | `"tolls"` \| `"highways"` \| `"ferries"` | `"tolls"` |

Examples:
- `"navigate to the nearest charger"` → `{intent: navigate_to, slots: {destination: "nearest charger"}}`
- `"take me home avoiding tolls"` → `{intent: navigate_to, slots: {destination: "home", avoid: "tolls"}}`

### `play_media`

Start media playback.

| Slot | Type | Example |
|---|---|---|
| `query` | string | `"Daft Punk"` |
| `media_type` | `"music"` \| `"podcast"` \| `"radio"` \| `"audiobook"` | `"music"` |
| `source` | `"spotify"` \| `"apple_music"` \| `"radio"` \| `"local"` | `"spotify"` |

### `vehicle_status`

Read-only query of vehicle state.

| Slot | Type |
|---|---|
| `metric` | `"fuel"` \| `"battery"` \| `"range"` \| `"tire_pressure"` \| `"speed"` \| `"odometer"` |

### `make_call`

Place a phone call.

| Slot | Type |
|---|---|
| `contact` | string |
| `number` | string |

### `adjust_setting`

Generic vehicle setting (volume, brightness, seat, mirrors, etc.).

| Slot | Type | Example |
|---|---|---|
| `setting` | string | `"volume"` |
| `value` | number \| string | `7` |
| `direction` | `"up"` \| `"down"` | `"up"` |

### `unknown`

Used for out-of-domain commands. **Slots are always empty.**

Examples:
- `"what's the weather in Tokyo?"` → `{intent: unknown, slots: {}, confidence: high}`
- `"tell me a joke"` → `{intent: unknown, slots: {}, confidence: high}`

## Schema rules

1. **Intent is required.** Always one of the 7 strings above.
2. **All slots are optional.** Output only the slots the user actually specified.
3. **Numbers are numbers, not strings.** `22` not `"22"`.
4. **No hallucinated slots.** If the user didn't say it, don't infer it. ("Make it warmer" should not include a specific `temperature`.)
5. **Confidence is `low` when** the intent is recognized but required information is missing, OR the command could plausibly match more than one intent.

## GBNF grammar

The grammar file at `models/intent.gbnf` enforces this schema at the token level during llama.cpp inference. It's machine-generated from this document — if you change the schema, regenerate the grammar.
