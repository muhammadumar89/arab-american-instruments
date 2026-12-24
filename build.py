#!/usr/bin/env python3
"""Build the Arab American Instruments site into ./site.

Run: python3 build.py
Pages, products and Design Lab notes live in this file as data. Videos are in
assets/video (credits in assets/video/CREDITS.md); product images in
assets/img/stock (Pexels photos of the use case, never our own boards). House style: no hyphens or dashes in copy, no prices,
no customer names, every banner a real world video.
"""
import html
import json
import os
import shutil
import subprocess
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
# Served at the domain root (GitHub Pages with the custom domain arabamerican.ai).
BASE = os.environ.get("AAI_BASE", "")
SITE_URL = os.environ.get("AAI_SITE_URL", "https://arabamerican.ai")
DOMAIN = "arabamerican.ai"
CONTACT = "hello@codeninjaconsulting.com"  # inbound router; change when AAI has its own mailbox
# /build/ posts here: Lambda aai-deployment-request (us-east-1, profile hyper-fde), source routine/request_lambda/handler.py,
# SES to CONTACT. Empty string falls back to the visitor's email app (the behaviour before 28 Nov 2026).
FORM_API = "https://rcf6q66ophmwuhi2cgtc4lwlvu0xxqtd.lambda-url.us-east-1.on.aws/"

TAGLINE = "Low-power edge devices for sensing, Satcoms and RT controls in Air Gapped Environments."

e = html.escape


def u(path):
    return BASE + path


# ---------------------------------------------------------------- data

LINES = {
    "sensing": {
        "name": "Sensing",
        "film": "dashcam-desert",
        "title": "Eyes and nerves at the edge.",
        "body": "Cameras, motion, heart rate, temperature and the vehicle's own data, turned into events on the device itself. Only the result leaves the unit.",
    },
    "satcoms": {
        "name": "Satcoms and mesh",
        "film": "dish-sunset",
        "title": "Links that hold when the network does not.",
        "body": "LoRa mesh, cellular and satellite in layers, so a message finds a way out of the desert, the sea or a closed site. Nothing is dropped; everything queues and catches up.",
    },
    "controls": {
        "name": "RT Controls",
        "film": "pumpjack-dusk",
        "title": "Real time control, close to the machine.",
        "body": "Interfaces that read and drive vehicles, pumps, valves and lines in milliseconds, with no cloud in the loop and nothing that phones home.",
    },
}

STATUS = {
    "fab": "Boards at fab",
    "final": "Design complete",
    "design": "In design",
    "concept": "Reference concept",
}

PRODUCTS = [
    {
        "slug": "fleet-vision-unit",
        "name": "Fleet Vision Unit",
        "line": "sensing",
        "status": "fab",
        "kind": "AI cameras for the cab and the road",
        "film": "dashcam-desert",
        "short": "Watches the driver and the road, runs the models on the unit and sends events and clips to your platform. Reads the vehicle's own data through the Vehicle Interface Module.",
        "images": [
            ("driving.jpg", "The road view: collision warnings, following distance and lane departure"),
            ("truck-driver-2.jpg", "The cab view: drowsiness, distraction and phone use, day and night"),
            ("trucks-parked.jpg", "One unit per vehicle, from a pilot batch to a national fleet"),
        ],
        "sections": [
            ("Driver, day and night", [
                "Drowsiness, distraction and phone use",
                "Seatbelt on or off",
                "Who is driving, matched to enrolled drivers",
                "Camera covered or no driver in the seat",
            ]),
            ("Road", [
                "Forward collision warning for vehicles, pedestrians and animals",
                "Following distance, lane departure and swerving",
                "Speed limit signs and traffic lights",
            ]),
            ("Location and driving", [
                "Live position, speed, heading and route history",
                "Trips, stops and idling",
                "Harsh braking, acceleration and cornering",
                "Crash, impact and rollover, and a knock while parked",
            ]),
            ("Video and status", [
                "A short clip with every event, and on a button press",
                "Continuous recording on the unit, pulled for any time later",
                "Live view on request",
                "Tamper, power loss and camera blocked alerts",
            ]),
        ],
        "specs": [
            ("Where it runs", "On the unit; only events and clips leave the vehicle"),
            ("Operating system", "Linux or Android, your choice, signed with keys you hold"),
            ("Links", "Cellular and GPS, with store and forward when there is no signal"),
            ("Vehicle data", "Through the Vehicle Interface Module"),
            ("In the cab", "Spoken alerts and a driver button"),
            ("Environment", "Sealed housing, built for desert heat"),
        ],
        "pairs": ["vehicle-interface-module"],
    },
    {
        "slug": "vehicle-interface-module",
        "name": "Vehicle Interface Module",
        "line": "controls",
        "status": "final",
        "kind": "Vehicle data and power gateway",
        "film": "truck-desert",
        "short": "Plugs into the vehicle's own port, reads speed, fuel, faults, hours and load, and powers the camera unit. Works on light trucks and heavy fleets alike.",
        "images": [
            ("truck-cab-bw.jpg", "The module sits out of sight below the dash and plugs into the vehicle's own port"),
            ("cluster.jpg", "Speed, fuel, faults and hours read from the vehicle, not estimated"),
        ],
        "sections": [
            ("Any vehicle", [
                "Ignition on and off",
                "Battery voltage and engine running",
                "Power for the camera unit, with a last message on power loss",
            ]),
            ("Light and medium trucks, diagnostic port", [
                "Engine speed, vehicle speed and coolant temperature",
                "Engine load and accelerator pedal",
                "Fault codes and warning lamps",
                "Vehicle ID, and fuel level and rate where the vehicle reports them",
            ]),
            ("Heavy trucks, fleet management port", [
                "Total fuel used, live fuel rate and economy",
                "Odometer, engine hours and distance to next service",
                "Brake, clutch and cruise control",
                "Axle weight, AdBlue level and driver hours where a tachograph is fitted",
            ]),
        ],
        "specs": [
            ("Ports", "Standard diagnostic and fleet management harnesses"),
            ("Power", "Vehicle battery in, regulated power out to the camera unit"),
            ("Fallback", "Where the vehicle gives no speed or distance, GPS does"),
        ],
        "pairs": ["fleet-vision-unit"],
    },
    {
        "slug": "field-band",
        "name": "Field Band",
        "line": "sensing",
        "status": "design",
        "kind": "Wearable for people in the field",
        "film": "walker-desert",
        "short": "A slim, sealed band that reports position, heart rate and skin temperature over a long range radio, calls for help with one button and lasts days on a charge.",
        "images": [
            ("watch-1.jpg", "A sealed band on the wrist reports position, heart rate and skin temperature for days"),
            ("watch-3.jpg", "One recessed button calls for help on every path at once"),
            ("tablet-engineer.jpg", "Guides and supervisors see their group on a hub or a tablet, with no network needed"),
        ],
        "sections": [
            ("What it reports", [
                "Position",
                "Heart rate and skin temperature",
                "Falls and stillness",
                "Battery level and an off wrist alert",
            ]),
            ("When something goes wrong", [
                "A recessed SOS button that goes out on every path at once",
                "Confirmation back to the wearer once help has the message",
                "A separation alarm when the wearer loses their group",
                "A light that shows only in an emergency, so rescuers can find the wearer at night",
            ]),
            ("Two builds", [
                "Long range radio only: the slimmest band and the longest charge",
                "Long range radio plus cellular: calls for help alone wherever there is phone signal",
            ]),
        ],
        "specs": [
            ("Radio", "Long range mesh radio; optional cellular"),
            ("Battery", "Several days per charge"),
            ("Sealing", "Sealed against rain and immersion, including the button"),
            ("Security", "Every message encrypted; charges only on your own docks"),
        ],
        "pairs": ["guide-hub", "patrol-gateway", "solar-relay", "charging-dock"],
    },
    {
        "slug": "guide-hub",
        "name": "Guide Hub",
        "line": "satcoms",
        "status": "concept",
        "kind": "Backpack gateway",
        "film": "radio-site",
        "short": "Carried at the front and back of a group, it collects every band in range and sends the data on by cellular, or by satellite when there is nothing else.",
        "images": [("radio-1.jpg", "The guide at the back of every group carries the hub and stays in touch"), ("tablet-engineer.jpg", "A phone or tablet app shows the guide every band in the group")],
        "sections": [
            ("What it does", [
                "Collects every band in the group",
                "Sends on by cellular, with satellite messaging as backup",
                "Queues messages locally and catches up when a link returns",
                "Shows the group on the guide's phone or tablet",
            ]),
        ],
        "specs": [
            ("Power", "Swappable pack, charged nightly"),
            ("Build", "Rugged sealed case, antenna on the strap"),
        ],
        "pairs": ["field-band", "patrol-gateway"],
    },
    {
        "slug": "patrol-gateway",
        "name": "Patrol Gateway",
        "line": "satcoms",
        "status": "concept",
        "kind": "Roof unit for patrol and safety vehicles",
        "film": "mojave-hwy",
        "short": "Reaches much further than a backpack. In search mode a missing band reports every few seconds and the display shows the signal strengthening as the vehicle closes in.",
        "images": [("truck-cab-bw.jpg", "A roof antenna on a magnetic mount and a rugged tablet in the cab"), ("radio-tower.jpg", "Cellular and satellite links reach out where the mesh ends")],
        "sections": [
            ("What it does", [
                "Long range mesh gateway with a roof antenna",
                "Cellular and satellite links",
                "A live map on a rugged tablet",
                "Search mode for a missing wearer",
            ]),
            ("Where it is used", [
                "Crowd routes and camps, to find a missing band wearer",
                "Remote and closed sites, where the mesh must reach past the fence line",
                "Patrol and safety vehicles working beyond cellular cover",
            ]),
        ],
        "specs": [("Power", "Vehicle supply")],
        "pairs": ["field-band", "guide-hub"],
    },
    {
        "slug": "solar-relay",
        "name": "Solar Relay",
        "line": "satcoms",
        "status": "concept",
        "kind": "Pole mounted mesh relay",
        "film": "solar-desert",
        "short": "Bolts onto a pole, runs on the sun and passes data pole to pole until it reaches one with a real uplink.",
        "images": [("solar-cam-1.jpg", "A sealed box, a panel and a battery on any pole"), ("weather-station.jpg", "Sensors and relays share the same pole and the same link"), ("radio-tower.jpg", "The last pole carries the uplink")],
        "sections": [
            ("What it does", [
                "Gateway for nearby bands and sensors",
                "Long range link to the next pole",
                "Health reports: battery, solar and temperature",
                "Uplink build adds cellular, satellite or microwave",
            ]),
        ],
        "specs": [
            ("Power", "Solar panel and a heat tolerant battery, sized for days without sun"),
            ("Bandwidth", "Hundreds of wearers on a narrowband link"),
        ],
        "pairs": ["field-band", "guide-hub"],
    },
    {
        "slug": "charging-dock",
        "name": "Charging Dock",
        "line": "satcoms",
        "status": "concept",
        "kind": "Camp dock for Field Bands",
        "film": "soldering",
        "short": "Charges, tests and pairs bands in one tray, and refuses anything that is not yours.",
        "images": [("radios.jpg", "Every unit charged, tested and paired in one place before it goes out")],
        "sections": [
            ("What it does", [
                "Charges a camp's bands overnight",
                "Accepts only your own bands",
                "A light per slot, and an alert if a battery fails",
                "Pairs bands to people, updates firmware and runs self tests",
            ]),
        ],
        "specs": [("Power", "Mains or generator")],
        "pairs": ["field-band"],
    },
]
PBY = {p["slug"]: p for p in PRODUCTS}

INDUSTRIES = [
    ("Fleets and logistics", "dashcam-desert", "Driver safety, vehicle data and video for fleets of heavy trucks.", ["fleet-vision-unit", "vehicle-interface-module"]),
    ("Crowd and walker safety", "walkers-desert", "Bands, hubs and relays that keep large groups covered on long routes far from the network.", ["field-band", "guide-hub", "solar-relay"]),
    ("Energy and pipelines", "pumpjacks-desert", "Sensing and control on wells, valves and lines, on links you own.", ["solar-relay", "vehicle-interface-module"]),
    ("Utilities and grid", "substation", "Monitoring and control near the equipment, isolated from the public internet.", ["site-camera", "solar-relay", "patrol-gateway"]),
    ("Agriculture and water", "irrigation", "Low power sensing and pump control across fields and wells.", ["solar-relay"]),
    ("Government and critical sites", "cams-sunset", "Vehicles, people and sites that must run inside a perimeter, on air gapped links, with hardware you can audit part by part.", ["fleet-vision-unit", "field-band", "patrol-gateway", "solar-relay"]),
    ("Remote and closed sites", "desert-aerial", "Border, camp and range sites where nothing may leave the perimeter.", ["patrol-gateway", "guide-hub"]),
    ("Telecom and satellite", "cell-tower", "Edge radios, relays and terminals for networks that must keep running.", ["solar-relay", "patrol-gateway"]),
    ("Ports and supply chain", "harbor-night", "Tracking and sensing for yards, terminals and the trucks that serve them.", ["fleet-vision-unit"]),
]

# Industry pages: one job an operator owns, answered by named devices (move 1, 8 Dec 2026).
IND_PAGES = {
    "Utilities and grid": {
        "slug": "utilities-and-grid",
        "seo": "Edge AI for utility and grid inspection",
        "tagline": "Line, pole and substation inspection at sites with no network.",
        "job": "One job: know the state of every line, pole and substation yard, including the ones far from coverage. Devices on the pole and at the gate read what they see on the unit and report over links the utility owns.",
        "desc": "Edge AI for utility and grid inspection: cameras and relays that watch lines, poles and substation yards with no network, owned by the operator.",
        "devices": ["site-camera", "solar-relay", "patrol-gateway"],
        "steps": [
            ("At the substation", "A Site Camera watches the yard, the gate and the fence line. It raises an event when a person or vehicle enters a zone, and keeps the video on site."),
            ("Along the line", "Solar Relays bolt onto poles, run on the sun and carry sensor readings and events pole to pole until one reaches an uplink."),
            ("On patrol", "A Patrol Gateway on the inspection vehicle picks up the mesh where it ends and shows each event on a live map in the cab."),
        ],
        "keeps": [
            "The video, which stays on the unit and leaves only as the clips you choose",
            "The models, as open weights you host and update with keys you hold",
            "The links, over your own mesh, radio, satellite or private network",
            "The records, on Command running on your own servers",
            "The design, the parts list and the firmware, handed over at the end of the build",
        ],
    },
}

# Country pages: the hardware side of an in country story, paired with a sister site page (move 2, 9 Dec 2026).
COUNTRY_PAGES = {
    "saudi-arabia": {
        "name": "Saudi Arabia",
        "code": "sa",
        "film": "riyadh-day",
        "seo": "Sovereign edge AI devices in Saudi Arabia",
        "tagline": "Headquartered in Riyadh. Built inside your perimeter in the Kingdom.",
        "lede": "Our devices run their vision and language models on the unit, inside your perimeter in the Kingdom. Models, video and records stay on your own servers.",
        "desc": "Sovereign edge AI devices in Saudi Arabia: cameras, relays and wearables that run open weight models inside your perimeter, from our Riyadh headquarters.",
        "devices": ["fleet-vision-unit", "site-camera", "solar-relay", "field-band"],
        "stays": [
            "The models, as open weights hosted on your servers in the Kingdom",
            "The video and sensor data, read on the unit where it is captured",
            "The records and the event history, on Command running inside your network",
            "The keys that sign every update, held by your own team",
            "The design, the parts list and the firmware, handed over at the end of the build",
        ],
        "links": [("Edge AI for utility and grid inspection", "/industries/utilities-and-grid/"), ("Air gapped AI", "/solutions/airgap/"), ("Sovereign edge AI", "/solutions/sovereignty/")],
        "sister": ("Read the sovereign AI operator brief for Saudi Arabia", "https://codeatoms.ai/saudi-arabia/"),
        "devices_h": "The devices asked for most in the Kingdom.",
        "stays_label": "What stays in the Kingdom",
        "from_label": "From Riyadh",
        "from_text": "Our headquarters is in Riyadh. Every unit runs its models on site and keeps working with every link down.",
    },
    # Move 3, 10 Dec 2026: the United States page answers the model origin question for US buyers.
    "united-states": {
        "name": "United States",
        "code": "us",
        "film": "dallas-sunset",
        "seo": "Sovereign edge AI devices in the United States",
        "tagline": "Headquartered in Dallas. US origin open weights where your rules require them.",
        "lede": "Our devices run open weight vision and language models on the unit, inside your perimeter. For buyers whose rules require it, every model on every device is a US origin open weight model.",
        "desc": "Sovereign edge AI devices in the United States: open weight models inside your perimeter, and US origin open weights for buyers whose rules require them.",
        "devices": ["fleet-vision-unit", "site-camera", "patrol-gateway", "vehicle-interface-module"],
        "stays": [
            "The models, as open weights hosted on your own servers, US origin when your rules require it",
            "The video and sensor data, read on the unit where it is captured",
            "The records and the event history, on Command running inside your network",
            "The keys that sign every update, held by your own team",
            "The design, the parts list and the firmware, handed over at the end of the build",
        ],
        "links": [("Sovereign edge AI", "/solutions/sovereignty/"), ("Air gapped AI", "/solutions/airgap/"), ("Edge AI for utility and grid inspection", "/industries/utilities-and-grid/"), ("Edge AI at the wayside for freight railroads", "/wayside/"), ("Edge AI for underground mines", "/underground/"), ("Edge AI devices for US airports", "/airports/")],
        "sister": ("See the register of American open weight models", "https://americanstack.ai/american-open-weight-models/"),
        "devices_h": "The devices asked for most in the United States.",
        "stays_label": "What stays inside your perimeter",
        "from_label": "From Dallas",
        "from_text": "Our United States headquarters is in Dallas. You choose the origin of every model, and each unit keeps working with every link down.",
        "origin": "us",
        "sister2": ("Which open weight models in our published designs come from US labs", "https://codeatoms.ai/us-origin-open-weights/"),
    },
}

NOTES = [
    {
        "slug": "edge-ai-security-what-leaves-the-device",
        "title": "Edge AI security: what leaves the device, and who decides",
        "sub": "Edge AI security is settled by four answers: where the models run, what crosses the link, who signs an update and who holds the keys.",
        "date": "15 Dec 2026",
        "film": "fence-dusk",
        "body": [
            ("p", "Edge AI security starts with one question: what leaves the device, and who decides."),
            ("p", "A camera or sensor that runs its own model can keep the video where it was captured. That changes what a security team has to review."),
            ("h", "Why edge AI changes the security review"),
            ("p", "A device that streams everything to a cloud service puts the video, the model and the update path outside the site. Each of those is a door someone else holds."),
            ("p", "A device that reads the video on the unit sends only events and short clips. The doors left to review are fewer, and they are yours."),
            ("h", "Four answers settle edge AI security"),
            ("table", [
                ["The question", "A secure answer"],
                ["Where do the models run?", "On the unit, from open weights you host"],
                ["What crosses the link?", "Events and short clips, over a link you own"],
                ["Who can push an update?", "Only your team, checked and signed by you"],
                ["Who holds the keys?", "You do, with the firmware source"],
            ]),
            ("h", "Where the device sits on the control network"),
            ("p", "The device sits beside the equipment it watches: the gate, the yard, the line or the vehicle. It reports over a mesh, a radio or a private network to Command on your own servers."),
            ("p", "There is no path to a public network unless you place one uplink. The drawing of that path is on one page."),
            ("h", "What to ask before a device enters a site"),
            ("p", "Ask what leaves the site with every link up, and what happens with every link down. Ask where each part comes from. Ask what you hold if the supplier is no longer there."),
            ("p", "When the answers are the device, your link and your team, the device is one your security team can sign off."),
            ("links", [("Where the device sits, drawn", "/inside-the-control-network/"), ("The device security review", "/security-review/"), ("Air gapped AI", "/solutions/airgap/"), ("Sovereign AI hardware", "/hardware/")]),
        ],
    },
    {
        "slug": "how-to-monitor-remote-sites-with-no-network",
        "title": "How to monitor remote sites with no network",
        "sub": "A remote site with no coverage can still be watched in real time. The decision moves onto the device, and the link carries only what matters.",
        "date": "8 Dec 2026",
        "film": "pumpjacks-desert",
        "body": [
            ("p", "Remote site monitoring with no network means the devices on the site decide for themselves, and only events travel."),
            ("p", "Wells, substations, pumping stations and relay huts sit far from coverage. The work of watching them should not depend on a link that comes and goes."),
            ("h", "Why the old way breaks at remote sites"),
            ("p", "A camera that streams video to a control room needs a fat, steady link. Far from town, that link is the first thing to fail."),
            ("p", "When it fails, the site goes dark. Someone drives out to check, often hours later."),
            ("h", "Move the decision onto the device"),
            ("p", "An edge AI device carries its own model. It reads every frame or reading where it is captured, and raises an event when it sees what it was asked to find."),
            ("p", "The site keeps watching with every link down. The record is kept on the unit until a link returns."),
            ("h", "What travels, and over what"),
            ("table", [
                ["What", "How big", "How it travels"],
                ["An event: a person at a gate, a fault, a level crossed", "A few bytes", "Mesh, radio or satellite, in seconds"],
                ["A short clip of the event", "Small", "When a link allows, or on request"],
                ["Continuous video", "Large", "Stays on the unit; pulled only when needed"],
            ]),
            ("h", "How a remote site stays connected"),
            ("p", "Relays on poles run on the sun and pass events from one to the next until one reaches an uplink. Where nothing reaches, a patrol vehicle collects the records as it drives past."),
            ("p", "Every link is one the operator owns, so nothing leaves the perimeter by accident."),
            ("h", "What to ask before you deploy"),
            ("p", "Ask whether each device still decides with every link down. Ask what leaves the site, and who chooses. Ask who holds the keys that sign an update."),
            ("p", "When the answers are on the device, only what you choose, and you, the site is monitored and stays yours."),
            ("links", [("Edge AI for utility and grid inspection", "/industries/utilities-and-grid/"), ("Air gapped AI", "/solutions/airgap/"), ("Edge AI devices", "/products/"), ("Sovereign AI hardware", "/hardware/")]),
        ],
    },
    {
        "slug": "what-is-sovereign-ai-hardware",
        "title": "What is sovereign AI hardware?",
        "sub": "Sovereign AI hardware runs its models on the unit, with open weights you host and keys you hold. Four layers decide whether a device qualifies.",
        "date": "1 Dec 2026",
        "film": "substation",
        "body": [
            ("p", "Sovereign AI hardware is equipment that runs AI models on the unit itself, under the control of the organisation that owns it."),
            ("p", "Most writing on the subject is about data centres. This note is about the other end: the devices in the field, where the data is first captured."),
            ("h", "Four layers decide whether AI hardware is sovereign"),
            ("table", [
                ["Layer", "The question to ask", "A sovereign answer"],
                ["The models", "Where do they run, and who holds the weights?", "On the device, as open weights you host"],
                ["The data", "What leaves the site?", "Only the events and clips you choose"],
                ["The keys", "Who signs an update?", "You, with keys you hold"],
                ["The design", "What arrives with the device?", "The design, the parts list and the firmware, handed over whole"],
            ]),
            ("h", "Sovereign AI hardware in the data centre and in the field"),
            ("p", "A sovereign data centre keeps the servers in the country. That settles where the models are trained and hosted."),
            ("p", "The field is a separate question. In a truck cab, at a gate or along a pipeline, sovereign AI hardware reads the data where it is captured and sends on only what the owner chooses."),
            ("h", "Where sovereign AI hardware is used"),
            ("p", "Fleets that keep their video in the country. Energy and water networks that run far from coverage. Ports, crowd routes and closed sites where the data must stay in."),
            ("p", "Commercial and national buyers ask for the same two things: a device that keeps working alone, and a record that stays theirs."),
            ("h", "What to ask a supplier of sovereign AI hardware"),
            ("p", "Ask whether the device still decides with every link down. Ask who can change the model, and whether you can read the weights. Ask what you would hold if the supplier closed tomorrow."),
            ("p", "When the answers are open weights you host, keys you hold and a design handed over whole, the hardware is sovereign."),
            ("h", "How to buy sovereign AI hardware"),
            ("p", "Start small and measure. A pilot of 10 to 100 units on one site, one route or one crew shows in ninety days whether the device decides alone and what you hold at the end."),
            ("links", [("See the ninety day pilot, week by week", "/pilot/")]),
            ("links", [("Sovereign AI hardware", "/hardware/"), ("Sovereign edge AI", "/solutions/sovereignty/"), ("Edge AI devices", "/products/"), ("Air gapped AI", "/solutions/airgap/"), ("Edge AI camera", "/products/cameras/")]),
        ],
    },
    {
        "slug": "how-to-choose-an-edge-ai-camera",
        "title": "How to choose an edge AI camera",
        "sub": "Six questions settle whether an edge AI camera fits a truck, a gate or a remote site, and who ends up holding the video.",
        "date": "26 Nov 2026",
        "film": "cams-sunset",
        "body": [
            ("p", "An edge AI camera runs its vision model inside the unit. That one fact changes what you should ask before you choose one."),
            ("p", "Resolution and lens still matter. The questions below matter more, because they decide what the camera can do alone and who controls what it sees."),
            ("h", "Six questions to ask about an edge AI camera"),
            ("table", [
                ["Question", "Why it matters", "A good answer"],
                ["Where does the vision model run?", "A camera that sends video away to be read stops detecting when the link drops", "On the camera, at full frame rate"],
                ["What leaves the site?", "A full video stream is costly to carry and hard to control", "Events and short clips you choose"],
                ["What happens with no signal?", "Trucks, gates and remote lines lose coverage every day", "Detection continues; clips are stored and forwarded"],
                ["Who holds the model weights?", "Whoever holds the weights decides what the camera can learn next", "You, as open weights you host"],
                ["Who signs the updates?", "An update you did not approve is a change you cannot explain", "You, with keys you hold"],
                ["How is it powered and linked?", "The mount decides the power and the link, and both limit the camera", "Vehicle power, mains or solar; your network, cellular or mesh"],
            ]),
            ("h", "Match the edge AI camera to where it mounts"),
            ("p", "In a truck cab the camera watches the road and the driver, and has to ride through heat, vibration and long gaps in coverage."),
            ("p", "At a gate or a yard it watches zones you draw, around the clock, and usually has mains power and your own network close by."),
            ("p", "On a pole in open country it runs from a panel and a battery, and sends events over a mesh link because nothing else reaches it."),
            ("h", "What a good edge AI camera gives the operator"),
            ("p", "An alert within seconds of the event, with a short clip as evidence. A record that stays on your site. A system that keeps working when the network does not."),
            ("p", "When the six answers above are yours, the camera is yours too: the model, the video and the keys stay inside your perimeter."),
            ("links", [("Edge AI camera", "/products/cameras/"), ("Sovereign AI hardware", "/hardware/"), ("What is air gapped AI?", "/lab/what-is-air-gapped-ai/")]),
        ],
    },
    {
        "slug": "what-is-air-gapped-ai",
        "title": "What is air gapped AI?",
        "sub": "Air gapped AI runs its models on devices and servers that never touch a public network. Here is what that takes in the field.",
        "date": "24 Nov 2026",
        "film": "radio-site",
        "body": [
            ("p", "Air gapped AI is AI that runs with no path to a public network. The models, the data they see and the answers they give all stay inside one perimeter."),
            ("links", [("Air gapped AI deployments", "/solutions/airgap/")]),
            ("p", "The idea is old in computing. What changed is that vision and language models now fit on a device at the edge, so the gap no longer costs you the intelligence."),
            ("h", "Connected AI and air gapped AI, side by side"),
            ("table", [
                ["Question", "Connected AI", "Air gapped AI"],
                ["Where the model runs", "A provider's cloud", "On the device and on your servers"],
                ["Where the data goes", "Out to the provider", "Nowhere outside the perimeter"],
                ["Who holds the weights", "The provider", "You, as open weights you host"],
                ["How updates arrive", "Pushed by the provider", "Carried in and approved by you"],
                ["What happens with no signal", "The service stops", "Work continues; devices store and forward"],
            ]),
            ("h", "Where air gapped AI runs"),
            ("p", "A truck cab far from coverage. A gate at a closed site. A line of poles across open desert. A walking route crowded with people and short on bandwidth."),
            ("p", "In each case the model sits where the event happens. The device decides, records and alerts on its own, then passes the event along a link the operator owns."),
            ("h", "What to ask a supplier"),
            ("p", "Ask where the weights live and who can change them. Ask what the device does when every link is down. Ask whether any part of the system calls home, even for a licence check."),
            ("p", "When the answers are open weights you hold, full operation offline and no outbound connection, the system is air gapped."),
            ("links", [("Air gapped AI operations", "/solutions/airgap/"), ("Sovereign edge AI", "/solutions/sovereignty/"), ("Edge AI devices", "/products/")]),
        ],
    },
    {
        "slug": "what-a-truck-will-tell-you",
        "title": "What a truck will tell you",
        "sub": "The data you get depends on the port the truck has. The table below sets out what each port provides.",
        "date": "11 Nov 2026",
        "film": "truck-desert",
        "body": [
            ("p", "Every fleet asks the same first question: what data will we get? The answer is not ours to give. It depends on the truck, and above all on which port sits under the dashboard."),
            ("p", "Three things work on any truck: ignition, battery voltage and whether the engine is running. Beyond that, light and medium trucks usually expose a 16 pin diagnostic port, and heavy trucks built for fleet management carry a 12 pin FMS port. The second gives far more."),
            ("table", [
                ["Data", "Any truck", "16 pin diagnostic", "12 pin FMS"],
                ["Ignition, battery, engine running", "Yes", "Yes", "Yes"],
                ["Engine speed, vehicle speed, coolant", "", "Yes", "Yes"],
                ["Engine load, accelerator pedal", "", "Yes", "Yes"],
                ["Fault codes, warning lamps", "", "Yes", "Newer trucks"],
                ["Vehicle ID", "", "Usually", "Yes"],
                ["Fuel level, live fuel rate", "", "Sometimes", "Yes"],
                ["Total fuel used, odometer, engine hours", "", "No", "Yes"],
                ["Brake, clutch, cruise control", "", "No", "Yes"],
                ["Axle weight, distance to service", "", "No", "Yes"],
                ["AdBlue level", "", "No", "Newer trucks"],
                ["Driver hours from the tachograph", "", "No", "If fitted"],
            ]),
            ("p", "Where the truck does not give speed or distance, GPS does. Where there is no signal, the unit keeps everything and sends it when coverage returns. Events and their clips go straight away; location and truck data follow every few seconds to a minute."),
            ("p", "So before we quote a fleet, we look at the trucks. A fleet of fleet managed heavy trucks gets the whole table; a fleet of light trucks gets the top half, and we say so up front."),
        ],
    },
]

# ---------------------------------------------------------------- positioning data

# A fixed site camera unit joins the line.
PRODUCTS.append({
    "slug": "site-camera",
    "name": "Site Camera",
    "line": "sensing",
    "status": "concept",
    "kind": "Fixed AI camera for yards, gates and sites",
    "film": "cams-sunset",
    "short": "The Fleet Vision Unit camera and AI stack in a fixed housing. Watches a gate, a yard or a line, runs the models on the unit and keeps the video on site.",
    "images": [("solar-cam-2.jpg", "A fixed unit on a pole, powered by the sun where there is no mains"), ("pole-cam-2.jpg", "Gates, yards and perimeter lines watched around the clock")],
    "sections": [
        ("What it watches", [
            "People and vehicles in zones you draw, at any hour",
            "Gates, loading bays and perimeter lines",
            "Safety vests, helmets and restricted areas",
            "Plates at close range",
        ]),
        ("How it stays yours", [
            "Models run on the unit; only events and clips leave it, and only to where you say",
            "Continuous recording kept on the unit, pulled on request",
            "Works over LoRa for events alone, or over your own network for video",
        ]),
    ],
    "specs": [
        ("Where it runs", "On the unit; only events and clips leave the site"),
        ("Operating system", "Linux or Android, your choice, signed with keys you hold"),
        ("Power", "Mains, PoE or the Solar Relay's panel and battery"),
        ("Links", "Your network, cellular, or LoRa for events only"),
    ],
    "pairs": ["fleet-vision-unit", "solar-relay"],
})
PBY = {p["slug"]: p for p in PRODUCTS}

# Product categories. Each holds devices from PRODUCTS.
CATEGORIES = [
    {
        "slug": "cameras", "name": "Vision at the Edge", "film": "dashcam-desert",
        "tag": "Cameras that run vision models on the unit",
        "title": "Vision models on the device. Nothing leaves that you did not choose.",
        "body": "Cab and road cameras, and fixed cameras for gates, yards and lines, each carrying its own vision model.",
        "devices": ["fleet-vision-unit", "site-camera"],
        "outcomes": ["safety", "security", "compliance"],
    },
    {
        "slug": "telematics", "name": "Vehicle Telematics", "film": "mojave-hwy",
        "tag": "The vehicle's own data, on your terms",
        "title": "Every vehicle's own data, on your terms.",
        "body": "A small gateway that plugs into the vehicle's own port, reads speed, fuel, faults, hours and load, adds GPS, and powers the camera unit. Where the vehicle gives nothing, GPS fills in.",
        "devices": ["vehicle-interface-module"],
        "outcomes": ["efficiency", "compliance", "security"],
    },
    {
        "slug": "workforce", "name": "People in the Field", "film": "walker-desert",
        "tag": "Wearables and hubs that work with no network at all", "desc": "Equipment for remote workers where there is no signal: a wearable band, a hub and a dock that report position and health and call for help with one button.",
        "title": "Know where every person is, and that they are well.",
        "body": "A sealed wrist band that reports position, heart rate and skin temperature for days on a charge, calls for help with one button, and keeps working when there is no signal of any kind.",
        "devices": ["field-band", "guide-hub", "charging-dock"],
        "outcomes": ["safety", "coverage"],
    },
    {
        "slug": "network", "name": "Air Gapped Links", "film": "dish-sunset",
        "tag": "Mesh, relays and uplinks you control end to end",
        "title": "Links that hold when the network does not, and never need it.",
        "body": "Mesh between devices, solar relays pole to pole, vehicle gateways, and one uplink only where you decide there should be one. Every message queues and catches up; nothing is dropped and nothing leaves without you.",
        "devices": ["solar-relay", "patrol-gateway", "guide-hub"],
        "outcomes": ["coverage", "security"],
    },
    {
        "slug": "command", "name": "Command", "film": "net-cables",
        "tag": "The platform where everything lands, hosted by you",
        "title": "One screen for the whole operation, inside your perimeter.",
        "body": "Live map, events and clips, alerts, trips and search mode, running in your data centre, on a site server, or on a laptop in camp. It speaks the devices' own protocol and runs the same language and vision models you run at the edge, so the stack stays yours end to end.",
        "devices": [],
        "outcomes": ["efficiency", "compliance", "security"],
        "features": [
            ("Live map", "Every vehicle, person and relay, with trips, stops and routes."),
            ("Events and clips", "Drowsiness, collision warnings, SOS and falls, each with its video and position."),
            ("Ask it in words", "A language model, hosted with the platform, answers questions over the fleet's own data."),
            ("Search mode", "A missing band reports every few seconds and the display shows the signal strengthening as the searcher closes in."),
            ("Device health", "Online, signal, storage, temperature, tamper and power loss for every unit."),
            ("Your hosting", "Air gapped by default. Your servers, your keys, your retention rules."),
        ],
    },
]
CBY = {c["slug"]: c for c in CATEGORIES}
CAT_OF = {d: c["slug"] for c in CATEGORIES for d in c["devices"]}

# One short line per device, in the Anduril manner.
TAGLINES = {
    "fleet-vision-unit": "Vision models on the unit. Only events leave the vehicle.",
    "vehicle-interface-module": "Vehicle data and power from the vehicle's own port.",
    "field-band": "Position and vital signs with no network.",
    "guide-hub": "Portable gateway for every band in a group.",
    "patrol-gateway": "Mesh gateway and search mode for patrol vehicles.",
    "solar-relay": "Solar powered mesh relay for poles and remote sites.",
    "charging-dock": "Charges, tests and pairs bands. Accepts only your own.",
    "site-camera": "Fixed AI camera. Recording kept on site.",
}

SOLUTIONS = [
    {
        "slug": "sovereignty", "name": "Sovereignty", "film": "chip-macro",
        "tag": "Own the design, the parts, the firmware and the keys",
        "title": "A stack nobody else holds the keys to.",
        "body": "Every device is handed over with its design files, its bill of materials naming the maker of every part, its firmware source and its signing keys. You can audit it, rebuild it, and run it without us.",
        "points": ["Design files, bill of materials and firmware source handed to the customer", "Signing keys held by you; no vendor update path you did not approve", "Every part traced to its maker and origin", "Build the next thousand units at any manufacturer you trust", "No subscription, no cloud dependency, no remote kill switch"],
        "devices": ["fleet-vision-unit", "vehicle-interface-module", "solar-relay"],
        "industries": ["Government and critical sites", "Utilities and grid", "Energy and pipelines"],
    },
    {
        "slug": "airgap", "name": "Air Gapped Operations", "film": "solar-desert",
        "tag": "Run the whole operation with nothing leaving the perimeter",
        "title": "Everything works inside the perimeter. Nothing has to leave.",
        "body": "Models run on the devices. Devices talk to each other over your own mesh. Command runs on your own servers. Where there is no network, nothing is lost: every device stores and forwards, and the uplink exists only where you decide.",
        "points": ["Vision and language models run on the device and on your servers", "Mesh links between devices with no public network in the loop", "Store and forward on every unit", "Command hosted in your data centre, on a site server, or in camp", "One uplink, where you choose, by cellular, satellite or microwave"],
        "devices": ["solar-relay", "patrol-gateway", "guide-hub", "field-band"],
        "industries": ["Government and critical sites", "Remote and closed sites", "Crowd and walker safety"],
    },
    {
        "slug": "safety", "name": "Safety and Risk", "film": "dashcam-desert",
        "tag": "Fewer accidents on the road and in the field",
        "title": "Detect the drowsy driver and the fallen worker in time.",
        "body": "The cab camera sees eyes closing, phone use and a missing seatbelt and alerts the driver in the cab. The road camera warns of a collision ahead. The band detects a fall and sends an SOS on every path at once.",
        "points": ["Drowsiness, distraction, phone use and seatbelt alerts spoken in the cab", "Forward collision, tailgating and lane departure warnings", "Harsh braking, cornering and impact events with video", "Falls, stillness and SOS from the wrist, confirmed back to the wearer"],
        "devices": ["fleet-vision-unit", "field-band", "guide-hub"],
        "industries": ["Fleets and logistics", "Crowd and walker safety", "Energy and pipelines"],
    },
    {
        "slug": "security", "name": "Security", "film": "fence-dusk",
        "tag": "Protect the assets and the devices that watch them",
        "title": "Tamper proof devices that report their own tampering.",
        "body": "Case opened, unit unmounted, camera covered, power cut, a knock while parked: the unit reports each one, and sends a last message before it goes dark. Site cameras watch gates, yards and perimeter lines around the clock.",
        "points": ["Tamper, unmount and camera blocked alerts", "Parked impact and tow away detection", "A last message on power loss", "Perimeter and gate watch with the models on the unit", "Every message encrypted end to end"],
        "devices": ["fleet-vision-unit", "site-camera", "vehicle-interface-module"],
        "industries": ["Government and critical sites", "Ports and supply chain", "Utilities and grid"],
    },
    {
        "slug": "compliance", "name": "Compliance and Records", "film": "terminal-timelapse",
        "tag": "Trips, hours, video and audits you can stand behind",
        "title": "A record of every trip, every event and every part.",
        "body": "Driver hours from the tachograph, odometer and engine hours from the vehicle, continuous recording on the unit for any time later, and a bill of materials that names the maker of every component.",
        "points": ["Trips with start, end, distance, duration, stops and idling", "Driver hours where a tachograph is fitted, and who was driving", "Continuous recording on the unit, pulled for any time later", "Event clips with position and time", "A traceable bill of materials for the device itself"],
        "devices": ["vehicle-interface-module", "fleet-vision-unit"],
        "industries": ["Fleets and logistics", "Ports and supply chain", "Utilities and grid"],
    },
    {
        "slug": "efficiency", "name": "Efficiency and Cost", "film": "truck-desert",
        "tag": "Fuel, idling, service and utilisation from the source",
        "title": "Cut fuel and downtime with numbers from the vehicle itself.",
        "body": "Live fuel rate, total fuel used, idling, engine load and distance to next service, read from the vehicle rather than estimated. Routes and utilisation from GPS on every vehicle and relay.",
        "points": ["Fuel level, live fuel rate and economy", "Idling and harsh driving by driver", "Fault codes, warning lamps and distance to next service", "Odometer, engine hours and axle weight", "Routes and utilisation across the fleet"],
        "devices": ["vehicle-interface-module", "fleet-vision-unit"],
        "industries": ["Fleets and logistics", "Agriculture and water", "Energy and pipelines"],
    },
    {
        "slug": "coverage", "name": "Coverage Off the Network", "film": "desert-aerial",
        "tag": "Keep working where there is no signal",
        "title": "The desert, the sea and the closed site, all covered.",
        "body": "Devices store everything with no signal and send it when a link returns. Bands reach hubs, hubs reach vehicles, relays pass messages pole to pole, and one uplink reaches out by cellular, satellite or microwave.",
        "points": ["Store and forward on every device", "Mesh between bands, hubs, vehicles and poles", "Solar relays that run for days without sun", "Cellular, satellite or microwave uplink where there is finally a link", "Hundreds of wearers on a narrowband link"],
        "devices": ["solar-relay", "patrol-gateway", "guide-hub", "field-band"],
        "industries": ["Crowd and walker safety", "Remote and closed sites", "Telecom and satellite"],
    },
]
SBY = {s["slug"]: s for s in SOLUTIONS}

# The four pillars under the home banner. Each carries the banner line.
PILLARS = [
    ("sovereignty", "Sovereign by design", "You own the design, the parts, the firmware and the keys. We hand it all over with the build.", "chip-macro", "/solutions/sovereignty/"),
    ("airgap", "Air gapped by default", "Models on the device, mesh between devices, Command on your servers. Nothing leaves that you did not choose.", "solar-desert", "/solutions/airgap/"),
    ("edge", "AI at the edge", "Vision and language models run on the hardware itself, on our own AI platform, with no cloud in the loop.", "engineer-scope", "/platform/"),
    ("field", "Built for the field", "Low power, sealed, store and forward, built inside your perimeter for your vehicles, your sites and your climate.", "truck-desert", "/hardware/"),
]

# Our AI platform. The parent stack, named.
PLATFORM = [
    ("01", "Praxis", "Designs the system: what each device senses, which model runs where, what the object model holds and who approves every action."),
    ("02", "Hyper Ontology", "The object model the devices and Command share: vehicles, people, sites, events and the relations between them."),
    ("03", "Hyper Pragma", "Runs the models and the workflows on the device and on your servers, air gapped, with the same code in both places."),
    ("04", "Hyper Engram", "The memory. What the fleet learned, what was decided and why, kept inside your perimeter and queryable in words."),
]
MODELS = [
    ("Vision models", "Driver state, road events, people and vehicles in zones, plates, helmets and vests, running on the unit at full frame rate."),
    ("Language models", "Hosted with Command on your servers. Ask the fleet a question in words and get an answer from its own data."),
    ("Open weights, your hosting", "Every model we ship runs from weights you hold, on hardware you own, with no outbound connection."),
]

# ---------------------------------------------------------------- chrome

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@400;500;600&family=Inter:wght@400;500&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">'

MARK = '<svg class="mark" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="18.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M7 27 Q20 4 33 27" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="7" cy="27" r="3" fill="currentColor"/><circle cx="33" cy="27" r="3" fill="currentColor"/></svg>'


def menu_products():
    cats = "".join(f'<a href="{u("/products/" + c["slug"] + "/")}"><b>{e(c["name"])}</b><span>{e(c["tag"])}</span></a>' for c in CATEGORIES)
    return f'<div class="ddgrid"><div class="ddcol">{cats}</div><div class="ddside"><span class="mono">Hardware</span><a href="{u("/hardware/")}"><b>All hardware</b><span>Every device in the stack</span></a><a href="{u("/platform/")}"><b>AI platform</b><span>The models and the stack that run on the hardware</span></a><a href="{u("/build/")}"><b>Request a deployment</b><span>From a pilot to a fleet, inside your perimeter</span></a></div></div>'


def menu_solutions():
    sols = "".join(f'<a href="{u("/solutions/" + s["slug"] + "/")}"><b>{e(s["name"])}</b><span>{e(s["tag"])}</span></a>' for s in SOLUTIONS)
    inds = "".join(f'<a href="{u("/industries/")}#{slugify(n)}"><b>{e(n)}</b></a>' for n, _, _, _ in INDUSTRIES)
    return f'<div class="ddgrid"><div class="ddcol">{sols}</div><div class="ddside"><span class="mono">Industries</span>{inds}</div></div>'


def header(active=""):
    def grp(name, href, menu):
        on = " on" if active.startswith(href) else ""
        return f'<div class="grp"><a class="tab{on}" href="{u(href)}">{name}<svg viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.2"/></svg></a><div class="dd">{menu}</div></div>'
    nav = grp("Products", "/products/", menu_products()) + grp("Solutions", "/solutions/", menu_solutions()) + f'<a class="tab{" on" if active == "/platform/" else ""}" href="{u("/platform/")}">Platform</a>' + f'<a class="tab{" on" if active == "/lab/" else ""}" href="{u("/lab/")}">Design Lab</a>' + f'<a class="tab{" on" if active == "/supply-chain/" else ""}" href="{u("/supply-chain/")}">Supply chain</a>' + f'<a class="tab{" on" if active == "/about/" else ""}" href="{u("/about/")}">About</a>'
    mobile = ""
    for title, items in [("Products", [(c["name"], "/products/" + c["slug"] + "/") for c in CATEGORIES] + [("All hardware", "/hardware/"), ("AI platform", "/platform/")]), ("Solutions", [(s["name"], "/solutions/" + s["slug"] + "/") for s in SOLUTIONS] + [("Industries", "/industries/")]), ("Company", [("Design Lab", "/lab/"), ("Supply chain", "/supply-chain/"), ("About", "/about/")])]:
        mobile += f'<span class="mono">{title}</span>' + "".join(f'<a href="{u(h)}">{e(n)}</a>' for n, h in items)
    return f'''<header class="top"><div class="pill">
<a class="brand" href="{u("/")}">{MARK}<span>Arab American Instruments</span></a>
<nav id="nav">{nav}</nav>
<a class="btn small" href="{u("/build/")}">Request a deployment</a>
<button class="menu" aria-label="Menu" aria-expanded="false"><span></span><span></span></button>
</div></header>
<div class="mnav" id="mnav">{mobile}<a class="btn" href="{u("/build/")}">Request a deployment</a></div>'''


def footer():
    prods = "".join(f'<a href="{u("/products/" + c["slug"] + "/")}">{e(c["name"])}</a>' for c in CATEGORIES) + f'<a href="{u("/hardware/")}">All hardware</a><a href="{u("/platform/")}">AI platform</a>'
    sols = "".join(f'<a href="{u("/solutions/" + s["slug"] + "/")}">{e(s["name"])}</a>' for s in SOLUTIONS) + f'<a href="{u("/industries/")}">Industries</a>'
    comp = "".join(f'<a href="{u(h)}">{n}</a>' for n, h in [("Supply chain", "/supply-chain/"), ("Design Lab", "/lab/"), ("Company profile", "/profile/"), ("Deploy with us", "/deploy-with-us/"), ("Request a deployment", "/build/")])
    return f'''<footer class="foot"><div class="wrap">
<div class="ftop"><p class="tag">{e(TAGLINE)}</p><a class="btn ghost" href="{u("/build/")}">Request a deployment</a></div>
<div class="fgrid">
<div><h4>Products</h4>{prods}</div>
<div><h4>Solutions</h4>{sols}</div>
<div><h4>Company</h4>{comp}</div>
<div><h4>Headquarters</h4><p><a href="{u("/saudi-arabia/")}">Riyadh, Saudi Arabia</a></p><p><a href="{u("/united-states/")}">Dallas, Texas, United States</a></p></div>
</div>
<div class="legal"><span>Arab American Instruments is a fully owned subsidiary of CodeNinja</span><span>&copy; 2026 Arab American Instruments</span></div>
</div></footer>'''


SCRIPT = '''<script>
(function(){
  function solid(){ document.body.classList.toggle('scrolled', window.scrollY>40); }
  solid(); window.addEventListener('scroll', solid, {passive:true});
  var mb=document.querySelector('.menu');
  if(mb){ mb.addEventListener('click',function(){ var o=document.body.classList.toggle('open'); mb.setAttribute('aria-expanded',o); }); }
  var grps=[].slice.call(document.querySelectorAll('.grp'));
  grps.forEach(function(g){ var t=g.querySelector('.tab');
    t.addEventListener('click',function(ev){ if(window.matchMedia('(hover: none)').matches||ev.detail===0){ ev.preventDefault(); var was=g.classList.contains('open'); grps.forEach(function(x){x.classList.remove('open')}); if(!was) g.classList.add('open'); } }); });
  document.addEventListener('click',function(ev){ if(!ev.target.closest('.grp')) grps.forEach(function(x){x.classList.remove('open')}); });
  var vids=[].slice.call(document.querySelectorAll('video[data-src]'));
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function load(v){ if(!v.src){ v.src=v.getAttribute('data-src'); } }
  if(!reduce && 'IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){ es.forEach(function(x){ var v=x.target;
      if(x.isIntersecting){ load(v); var p=v.play(); if(p&&p.catch){p.catch(function(){});} } else { v.pause(); } }); },{rootMargin:'200px 0px'});
    vids.forEach(function(v){ io.observe(v); });
  }
  var f=document.getElementById('buildform'), t0=Date.now();
  if(f){ f.addEventListener('submit',function(ev){ ev.preventDefault();
    var d=new FormData(f), o={}, lines=[]; d.forEach(function(val,k){ if(val){ o[k]=val; if(k!=='website') lines.push(k+': '+val); } });
    var sent=f.querySelector('.sent'), fail=f.querySelector('.fail'), b=f.querySelector('button[type=submit]'), api='%s';
    if(!api){ var subj='Deployment request: '+(d.get('Organisation')||'')+' '+(d.get('Platform')||'');
      window.location.href='mailto:%s?subject='+encodeURIComponent(subj)+'&body='+encodeURIComponent(lines.join('\\n')); sent.hidden=false; return; }
    o.elapsed=Date.now()-t0; o.page=location.href; b.disabled=true; b.textContent='Sending'; fail.hidden=true;
    fetch(api,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(o)})
      .then(function(r){ return r.json().then(function(j){ return j; }); })
      .then(function(j){ if(!j||!j.ok){ throw new Error((j&&j.error)||''); }
        f.reset(); sent.hidden=false; b.textContent='Request sent'; if(window.gtag){ gtag('event','generate_lead',{form:'build'}); } })
      .catch(function(err){ b.disabled=false; b.textContent='Send the request'; if(err&&err.message){ fail.textContent=err.message; } fail.hidden=false; });
  }); }
})();
</script>''' % (FORM_API, CONTACT)


# Search engine ownership proofs (Search Console URL prefix property, Bing Webmaster Tools). Keep them: removal unverifies.
GOOGLE_VERIFY_FILE = "google5c8034f5c559d4ab.html"
BING_VERIFY = "C0BA30668F739D132B60D2147D569A8E"
BING_VERIFY_2 = "46BBC66EF7F3D4373C1B99162097366F"  # second Bing Webmaster Tools account (the work account signed in to Chrome), added 4 Dec 2026

ORG_ID = SITE_URL + "/#organization"
CRUMBS = {"/": "Home", "/products/": "Products", "/hardware/": "Hardware", "/solutions/": "Solutions", "/lab/": "Design Lab", "/industries/": "Industries"}

# Search titles: what a searcher types comes first; locked terms lead on their owning page (routine/locked.json).
# The home page is frozen (brand query at Google position 1) and is not listed here. H1 and breadcrumbs keep the short title.
SEO_TITLES = {
    "/hardware/": "Sovereign AI Hardware",
    "/products/": "Edge AI Devices for Air Gapped Sites",
    "/solutions/airgap/": "Air Gapped AI for Operations Off the Network",
    "/products/cameras/": "Edge AI Camera for Fleets, Gates and Sites",
    "/solutions/sovereignty/": "Sovereign Edge AI Inside Your Perimeter",
    "/platform/": "Edge AI Platform: Models On the Device",
    "/about/": "About Arab American Instruments, Riyadh and Dallas",
    "/build/": "Request an Edge AI Deployment",
    "/hardware/choose/": "Which Edge AI Device Fits Your Site?",
    "/hardware/guide-hub/": "Guide Hub: Portable Gateway for Group Tracking",
    "/solutions/": "Sovereign AI Solutions for Edge Operations",
    "/industries/": "Edge AI by Industry: Fleets, Energy, Ports",
    "/lab/": "Design Lab: Notes on Edge AI Hardware",
    "/supply-chain/": "Own Your Hardware Supply Chain",
    "/products/command/": "Self Hosted Command Platform for Edge Devices",
    "/products/telematics/": "Vehicle Telematics on Your Own Servers",
    "/products/network/": "Air Gapped Satellite and Mesh Links",
    "/products/workforce/": "Wearables for People in the Field",
    "/solutions/compliance/": "Compliance and Records Kept On Site",
    "/solutions/coverage/": "Edge AI Coverage Off the Network",
    "/solutions/efficiency/": "Fleet Efficiency and Cost with Edge AI",
    "/solutions/safety/": "Safety and Risk with Edge AI",
    "/solutions/security/": "Site Security with Edge AI Cameras",
    "/lab/what-a-truck-will-tell-you/": "What a Truck Will Tell You: Fleet Vehicle Data",
    "/lab/what-is-air-gapped-ai/": "What Is Air Gapped AI? Models That Never Touch a Public Network",
    "/lab/how-to-choose-an-edge-ai-camera/": "How to Choose an Edge AI Camera: Six Questions to Ask",
    "/lab/what-is-sovereign-ai-hardware/": "What Is Sovereign AI Hardware? Four Layers You Should Hold",
}
# Lab notes that serve as stepping stones to a locked term: each is shown on the term's owning page and links back to it.
LAB_FOR = {"/industries/utilities-and-grid/": ["how-to-monitor-remote-sites-with-no-network"], "/products/cameras/": ["how-to-choose-an-edge-ai-camera"], "/hardware/": ["what-is-sovereign-ai-hardware"]}
# One sentence under the H1 of each locked term's owning page that answers the term in its own words (routine/locked.json).
ANSWERS = {
    "/solutions/": "Seven edge AI solutions on hardware you own: sovereignty, air gapped operations, safety and risk, security, compliance and records, efficiency and cost, and coverage off the network.",
    "/hardware/": "Sovereign AI hardware is a device that runs its vision and language models on the unit, with open weights you host and keys you hold.",
    "/products/": "Edge AI devices run vision and language models on the unit itself, so decisions are made where the data is captured.",
    "/solutions/airgap/": "Air gapped AI runs open weight vision and language models on devices and servers that never touch a public network.",
    "/products/cameras/": "An edge AI camera runs its vision model on the unit and sends only events and short clips, so the video stays on your site.",
    "/solutions/sovereignty/": "Sovereign edge AI keeps the models, the devices and the keys inside your perimeter: open weights, self hosted, owned outright.",
    "/products/network/": "Air gapped links are mesh radios, solar relays and vehicle gateways that carry events between your devices and your servers with no public network in the loop.",
}
# One question in the term's own words with a short table, on each locked term's owning page (routine/locked.json).
TERM_QA = {
    "/hardware/": ("What makes AI hardware sovereign?", "Sovereign AI hardware is judged by who holds each layer. Four questions settle it.", [
        ["Layer", "Rented AI hardware", "Sovereign AI hardware"],
        ["The models", "Run in a provider's cloud", "Run on the device, as open weights you host"],
        ["The data", "Leaves for someone else's servers", "Stays inside your perimeter"],
        ["The keys", "Held by the vendor", "Held by you"],
        ["The design", "Sealed", "Handed over whole"],
    ]),
    "/products/": ("What are edge AI devices?", "Edge AI devices are cameras, gateways, wearables and relays that run their models where the data is captured.", [
        ["Device type", "What it does at the edge", "Device"],
        ["Camera", "Runs vision models for people, vehicles and events", "Fleet Vision Unit, Site Camera"],
        ["Vehicle gateway", "Reads the vehicle's own data and adds position", "Vehicle Interface Module"],
        ["Wearable", "Reports position and heart rate, and calls for help", "Field Band"],
        ["Relay and gateway", "Carries events over mesh links, stores and forwards", "Solar Relay, Patrol Gateway, Guide Hub"],
    ]),
    "/products/cameras/": ("What is an edge AI camera?", "An edge AI camera carries its vision model inside the unit. It watches, decides and alerts on its own, with or without a network.", [
        ["Question", "Cloud camera", "Edge AI camera"],
        ["Where the vision model runs", "In a data centre", "On the camera"],
        ["What leaves the site", "The full video stream", "Events and short clips you choose"],
        ["What happens with no signal", "Detection stops", "Detection continues; clips are stored and forwarded"],
        ["Who keeps the video", "The service provider", "You, on your own site"],
    ]),
    "/solutions/airgap/": ("How does air gapped AI work?", "Air gapped AI works by keeping every step inside the perimeter.", [
        ["Step", "Where it happens"],
        ["The model sees the event", "On the device"],
        ["The device decides and records", "On the device, with no network needed"],
        ["The event travels", "Over mesh links you own"],
        ["The operator reads it", "On Command, hosted on your servers"],
        ["Updates arrive", "Carried in and approved by you"],
    ]),
    "/solutions/sovereignty/": ("What is sovereign edge AI?", "Sovereign edge AI puts the models, the devices and the keys in your hands.", [
        ["What you hold", "What it means in the field"],
        ["Open weights", "The models are yours to host, inspect and keep"],
        ["The devices", "Built inside your perimeter and owned outright"],
        ["The signing keys", "An update reaches a unit only when you approve it"],
        ["The data", "Events and video stay on your servers"],
    ]),
}
TERM_CMP = {
    "/solutions/airgap/": ("Air gapped AI, on premises AI and cloud AI compared", "The three differ in one thing: whether a path to a public network exists.", [
        ["Question", "Cloud AI", "On premises AI", "Air gapped AI"],
        ["Where the models run", "On a provider's servers", "On your servers", "On your devices and your servers"],
        ["Path to a public network", "Always", "Usually, for updates and support", "None"],
        ["How updates arrive", "Pushed by the provider", "Downloaded over a link", "Carried in and signed by you"],
        ["What happens with every link down", "The service stops", "The site keeps working", "Every device keeps working"],
        ["Who holds the data", "The provider", "You", "You, inside one perimeter"],
    ], ("How sovereign edge AI puts the keys in your hands", "/solutions/sovereignty/")),
    "/products/cameras/": ("Where an edge AI camera is used", "The camera is the same idea everywhere. What changes is what the model is asked to find.", [
        ["Where", "What the edge AI camera watches", "Device"],
        ["Truck and bus cabs", "The driver and the road ahead, day and night", "Fleet Vision Unit"],
        ["Gates and loading bays", "People and vehicles in zones you draw, and plates at close range", "Site Camera"],
        ["Yards, ports and depots", "Movement in restricted areas at any hour", "Site Camera"],
        ["Work sites", "Safety vests and helmets", "Site Camera"],
        ["Perimeter lines far from mains power", "People and vehicles at the line, with the video kept on the unit", "Site Camera"],
    ], ("See how edge AI cameras lower safety risk", "/solutions/safety/")),
    "/solutions/sovereignty/": ("Sovereign edge AI, sovereign cloud and public cloud AI compared", "All three promise control. They differ in where the models run and who holds the keys.", [
        ["Question", "Public cloud AI", "Sovereign cloud", "Sovereign edge AI"],
        ["Where the models run", "In a provider's data centre", "In a data centre in your country", "On devices in the field and on your servers"],
        ["Where the data is read", "After it leaves the site", "After it leaves the site", "Where it is captured"],
        ["Who holds the keys", "The provider", "The cloud operator", "You"],
        ["What happens with every link down", "The service stops", "The service stops", "Every device keeps working"],
        ["Who owns the hardware", "The provider", "The cloud operator", "You, outright"],
    ], ("See the sovereign AI hardware these models run on", "/hardware/")),
}
TERM_FAQ = {
    "/products/workforce/": ("Questions about equipment for remote workers", [
        ("What equipment do remote workers need when there is no signal?", "A wearable that reports position, heart rate and skin temperature on its own, a hub that collects those reports on site, and a dock that charges and syncs the bands at the end of a shift. Field Band, Guide Hub and Charging Dock do this with no cellular or satellite link at all.", ("See the Field Band", "/hardware/field-band/")),
        ("How does a remote worker call for help with no network?", "One button on the Field Band raises an alert. The band passes it hand to hand through other bands and hubs nearby until it reaches a Guide Hub, which tells the supervisor on site.", ("See the Guide Hub", "/hardware/guide-hub/")),
        ("Who sees the location and health data?", "Only your own team. The readings stay on the band, the hub and Command running inside your network, and nothing is sent to an outside service.", ("How ownership works", "/supply-chain/")),
    ]),
    "/united-states/": ("Questions about sovereign edge AI in the United States", [
        ("Can the devices run only US origin models?", "Yes. Choose US origin open weights on the request and every vision and language model on every device comes from a US developer, hosted on your own servers.", ("See the register of American open weight models", "https://americanstack.ai/american-open-weight-models/")),
        ("Where do the models run?", "On the unit itself, and on Command running inside your network. Nothing needs a service outside your perimeter, and every device keeps working with every link down.", ("How air gapped AI works", "/solutions/airgap/")),
        ("Who owns the devices and the data?", "You do, outright. The video stays on the unit, the models are yours to host and update, and every update is signed with keys you hold.", ("How ownership works", "/supply-chain/")),
    ]),
    "/saudi-arabia/": ("Questions about sovereign edge AI in Saudi Arabia", [
        ("Can the AI models stay inside Saudi Arabia?", "Yes. Every device runs open weight models on the unit, and Command runs on your own servers in the Kingdom. Nothing needs a service outside your network.", None),
        ("Which devices are deployed most in the Kingdom?", "Fleet Vision Units on trucks and buses, Site Cameras at gates and yards, Solar Relays across open ground, and Field Bands for crews working in heat and remote sites.", ("All hardware", "/hardware/")),
        ("Who owns the devices and the data?", "You do, outright. The video stays on the unit, the models are yours to host and update, and every update is signed with keys you hold.", ("How ownership works", "/supply-chain/")),
    ]),
    "/industries/utilities-and-grid/": ("Questions about edge AI for utilities", [
        ("How is edge AI used in utility and grid inspection?", "Cameras and sensors at substations and on poles run their models on the unit. They raise events for intrusions, faults and changes in the yard or along the line, and send them over links the utility owns.", None),
        ("Does grid inspection with edge AI need a network?", "No. Each device decides alone and stores what it sees. Relays carry events pole to pole, and a patrol vehicle collects them where nothing else reaches.", ("See how air gapped AI works", "/solutions/airgap/")),
        ("Who owns the video and the data?", "The operator does. Video stays on the unit, the models are open weights you host, and every update is signed with keys you hold.", ("How ownership works", "/supply-chain/")),
    ]),
    "/solutions/airgap/": ("Questions about air gapped AI", [
        ("What is an air gap in AI?", "An air gap in AI is the absence of any path between the system and a public network. The models, the data they see and their answers stay inside one perimeter.", None),
        ("What does air gapped mean for the devices?", "Each device carries its own model and keeps working with every link down. It stores what it sees and forwards it over links you own.", None),
        ("Where is air gapped AI used?", "At closed sites, on remote roads and pipelines, at gates and yards, and on crowded walking routes. Anywhere the data must stay in or the network cannot be counted on.", None),
        ("What software does air gapped AI run on?", "Open weight vision and language models on each device, and Command on your own servers. Every part is installed, run and updated inside the perimeter.", None),
        ("Is air gapped AI the same as private cloud AI?", "A private cloud still sits on a network you connect to. Air gapped AI has no path out at all: the devices, the links and the servers are yours.", None),
        ("How do air gapped AI models get updates?", "Updates are carried in, checked and signed by you. A unit accepts a new model only with your approval.", ("Read the full note on air gapped AI", "/lab/what-is-air-gapped-ai/")),
        ("What should a tender for air gapped AI devices ask?", "Who holds the signing keys, what keeps running with every uplink down, what leaves each device, whose models it runs and how acceptance is tested with every link pulled. Twelve questions in that order are ready to paste into a tender.", ("Questions to put in your tender", "/tender-questions/")),
    ]),
    "/hardware/": ("Questions about sovereign AI hardware", [
        ("What is sovereign AI hardware?", "Sovereign AI hardware is equipment that runs AI models on the unit itself, under the control of the organisation that owns it. The models are open weights you host, and the data stays inside your perimeter.", None),
        ("Who needs sovereign AI hardware?", "Operators whose data must stay on the site or in the country: fleets, energy and water networks, ports, crowd routes and closed sites. Commercial and national buyers use the same stack.", None),
        ("How does sovereign AI hardware compare with a cloud AI service?", "A cloud service reads your data on someone else's servers. Sovereign AI hardware reads it where it is captured and sends only what you choose.", None),
        ("Can sovereign AI hardware work with no network?", "Yes. Each device carries its own model, keeps deciding with every link down, and forwards its records over links you own.", ("See how air gapped AI works", "/solutions/airgap/")),
    ]),
    "/products/": ("Questions about edge AI devices", [
        ("What is an edge AI device?", "An edge AI device is a camera, gateway, wearable or relay that runs its AI model on the unit. It decides where the data is captured, with no round trip to a data centre.", None),
        ("What are examples of edge AI devices?", "A camera that reads a road or a gate, a module that reads a vehicle's own data, a wrist band that calls for help, and a relay that carries events across open ground.", None),
        ("Why run AI at the edge?", "Decisions arrive in time, the link carries events in place of full video, and the work continues when the network drops. The data stays on your site.", None),
        ("Do edge AI devices need the internet?", "Ours work without it. Each unit decides alone and forwards its records over mesh, satellite or cellular links you choose.", ("See how air gapped AI works", "/solutions/airgap/")),
    ]),
    "/products/cameras/": ("Questions about edge AI cameras", [
        ("How does an edge AI camera work?", "The camera carries a vision model inside the unit. It reads each frame as it is captured and raises an event when it sees what you asked it to find.", None),
        ("What can an edge AI camera detect?", "Driver state and road events from the cab, and people and vehicles in zones at a gate, a yard or a line. The models run on the unit at full frame rate.", None),
        ("Does an edge AI camera need the internet?", "Detection runs on the camera with every link down. Clips are stored on the unit and forwarded when a link returns.", None),
        ("Who keeps the video from an edge AI camera?", "You do. Video stays on your site, and only the events and short clips you choose leave the camera.", ("How to choose an edge AI camera", "/lab/how-to-choose-an-edge-ai-camera/")),
        ("How do we test an edge AI camera before we accept it?", "Pull every link, power cycle the camera, replay the recording from the unit, restore only the link you own, then offer it an update you did not sign. Your own team runs the six checks and marks each pass or fail.", ("The disconnected restart test", "/acceptance-test/")),
    ]),
    "/solutions/sovereignty/": ("Questions about sovereign edge AI", [
        ("What does sovereign mean in edge AI?", "Sovereign means the owner controls every layer: the models, the devices, the keys and the data. Nothing depends on a service outside the perimeter.", None),
        ("How does sovereign edge AI compare with a sovereign cloud?", "A sovereign cloud keeps the data centre in the country. Sovereign edge AI also runs the models on devices in the field, so the data is read where it is captured.", None),
        ("Which models run on sovereign edge AI devices?", "Open weight vision and language models that you host. Vision runs on the device, and language runs with Command on your own servers.", None),
        ("Who holds the keys in sovereign edge AI?", "You do. Every update is signed with keys you hold, and a unit accepts it only with your approval.", ("How ownership works", "/supply-chain/")),
    ]),
}


def term_faq(path):
    if path not in TERM_FAQ:
        return ""
    h, qs = TERM_FAQ[path]
    items = "".join(f'<div class="faq"><h3>{e(q)}</h3><p>{e(a)}</p>{f"""<p><a href="{l[1] if l[1].startswith("http") else u(l[1])}">{e(l[0])}</a></p>""" if l else ""}</div>' for q, a, l in qs)
    return f'<section class="detail faqs"><div class="wrap">{label("Questions")}<h2>{e(h)}</h2><div class="faqgrid">{items}</div></div></section>'


def ld_faq(path):
    if path not in TERM_FAQ:
        return None
    return [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a, _ in TERM_FAQ[path][1]]}]


MONTHS = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def iso_date(d):
    day, mon, year = d.split()
    return f"{int(year):04d}-{MONTHS[mon]:02d}-{int(day):02d}"


def ld_org():
    """Organization: who we are, where, and whose subsidiary. Founders carry their own profiles; no sameAs to another company."""
    return {
        "@context": "https://schema.org", "@type": "Organization", "@id": ORG_ID,
        "name": "Arab American Instruments", "alternateName": "AAI", "url": SITE_URL + "/",
        "logo": SITE_URL + "/assets/img/mark.svg", "image": SITE_URL + "/assets/video/home-montage.jpg",
        "description": TAGLINE,
        "address": [
            {"@type": "PostalAddress", "addressLocality": "Riyadh", "addressCountry": "SA"},
            {"@type": "PostalAddress", "addressLocality": "Dallas", "addressRegion": "TX", "addressCountry": "US"},
        ],
        "parentOrganization": {"@type": "Organization", "name": "CodeNinja", "url": "https://codeatoms.ai/"},
        "founder": [{"@type": "Person", "name": L["name"], "jobTitle": L["title"], "sameAs": L["link"]} for L in LEADERS],
    }


def ld_crumbs(path, title):
    parts = [x for x in path.strip("/").split("/") if x]
    items, acc = [("Home", "/")], "/"
    for i, seg in enumerate(parts):
        acc += seg + "/"
        items.append((title if i == len(parts) - 1 else CRUMBS.get(acc, seg.replace("-", " ").title()), acc))
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE_URL + p} for i, (n, p) in enumerate(items)]}


def ld_tags(path, title, ld):
    blocks = list(ld or []) + ([ld_crumbs(path, title)] if path != "/" else [])
    return "".join('<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False).replace("</", "<\\/") + "</script>\n" for b in blocks)


class _MD(HTMLParser):
    """Minimal HTML to Markdown for the page's <main>: headings, paragraphs, lists, links. Media and scripts dropped."""
    BLOCK = {"p", "div", "section", "article", "li", "h1", "h2", "h3", "h4", "figcaption", "tr", "br", "span"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.href, self.link = [], 0, None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "video", "svg", "select", "noscript"):
            self.skip += 1
        elif tag in ("h1", "h2", "h3", "h4"):
            self.out.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in self.BLOCK:
            self.out.append("\n\n" if tag != "span" else " ")
        elif tag == "a" and a.get("href", "").startswith(("/", "http", "mailto:")):
            h = a["href"]
            if BASE and h.startswith(BASE):
                h = h[len(BASE):]
            self.href = SITE_URL + h if h.startswith("/") else h
            self.link = []

    def handle_endtag(self, tag):
        if tag in ("script", "style", "video", "svg", "select", "noscript"):
            self.skip = max(0, self.skip - 1)
        elif tag == "a" and self.href is not None:
            t = " ".join("".join(self.link).split())
            self.out.append(f"[{t}]({self.href})" if t else "")
            self.href = None
        elif tag in self.BLOCK and tag != "span":
            self.out.append("\n")

    def handle_data(self, d):
        if self.skip:
            return
        (self.link if self.href is not None else self.out).append(d)

    def text(self):
        lines = [" ".join(l.split()) for l in "".join(self.out).split("\n")]
        md, blank = [], False
        for l in lines:
            if not l or l in ("-", "#", "##", "###"):
                if md and not blank:
                    md.append("")
                blank = True
                continue
            md.append(l)
            blank = False
        return "\n".join(md).strip() + "\n"


def to_md(path, full, desc, body):
    m = _MD()
    m.feed(body)
    return f"# {full}\n\n> {desc}\n\nSource: {SITE_URL}{path}\n\n" + m.text()


# Google Analytics 4: property "Arab American Instruments (arabamerican.ai)" in the signed in Analytics account, its own
# property, created 28 Nov 2026 by the daily run. Empty GA4_ID removes the tag from every page.
GA4_ID = "G-E429KMP9BY"
GA4_TAG = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>'
           f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA4_ID}');</script>") if GA4_ID else ""

MD = []  # (path, full title, desc, markdown) for llms.txt, llms-full.txt and index.md copies


def page(path, title, desc, body, active="", ld=None):
    t = SEO_TITLES.get(path, title)
    full = t if t == "Arab American Instruments" or "Arab American Instruments" in t else f"{t} | Arab American Instruments"
    canon = SITE_URL + path
    doc = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE_URL}/assets/video/home-montage.jpg"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#010101">
{f'<meta name="msvalidate.01" content="{BING_VERIFY}">' + chr(10) + f'<meta name="msvalidate.01" content="{BING_VERIFY_2}">' + chr(10) if path == "/" else ""}{ld_tags(path, title, ld)}<link rel="icon" href="{u("/assets/img/mark.svg")}" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="{u("/assets/site.css")}">
{GA4_TAG}
</head><body>
{header(active)}
<main>{body}</main>
{footer()}
{SCRIPT}
</body></html>
'''
    dest = os.path.join(OUT, path.strip("/"), "index.html") if path != "/" else os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as fh:
        fh.write(doc)
    md = to_md(path, full, desc, body)
    with open(os.path.join(os.path.dirname(dest), "index.md"), "w") as fh:
        fh.write(md)
    MD.append((path, full, desc, md))
    PAGES.append(path)


def redirect(path, to):
    dest = os.path.join(OUT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as fh:
        fh.write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved</title><meta http-equiv="refresh" content="0;url={u(to)}"><link rel="canonical" href="{SITE_URL}{to}"><meta name="robots" content="noindex"></head><body><p>This page has moved to <a href="{u(to)}">{to}</a>.</p></body></html>')


PAGES = []

# ---------------------------------------------------------------- blocks


def label(text):
    return f'<p class="label"><span class="sq"></span>{e(text)}</p>'


def video_tag(slug, hero=False):
    v = f"/assets/video/{slug}"
    if hero:
        sm = f'<source src="{u(v + "-sm.mp4")}" type="video/mp4" media="(max-width:700px)">' if os.path.exists(os.path.join(ROOT, "assets", "video", slug + "-sm.mp4")) else ""
        return f'<video autoplay muted loop playsinline preload="auto" poster="{u(v + ".jpg")}" aria-hidden="true">{sm}<source src="{u(v + ".mp4")}" type="video/mp4"></video>'
    return f'<video muted loop playsinline preload="none" poster="{u(v + ".jpg")}" data-src="{u(v + ".mp4")}" aria-hidden="true"></video>'


def banner(slug, inner, cls="", hero=False):
    return f'<section class="banner {cls}"><img class="poster" src="{u("/assets/video/" + slug + ".jpg")}" alt="" aria-hidden="true">{video_tag(slug, hero)}<div class="scrim"></div><div class="inner">{inner}</div></section>'


def split(kicker, title, text, media, links="", side="right", cls="", h="h2"):
    ln = f'<div class="plinks">{links}</div>' if links else ""
    txt = f'<div class="col text">{label(kicker) if kicker else ""}<{h}>{title}</{h}><p class="lede">{text}</p>{ln}</div>'
    med = f'<div class="col media">{media}</div>'
    order = txt + med if side == "right" else med + txt
    return f'<section class="split {side} {cls}"><div class="wrap grid2">{order}</div></section>'


def panel_video(slug, caption=""):
    cap = f'<figcaption>{e(caption)}</figcaption>' if caption else ""
    return f'<figure class="panel"><img src="{u("/assets/video/" + slug + ".jpg")}" alt="" loading="lazy">{video_tag(slug)}{cap}</figure>'


def panel_img(src, caption="", alt=""):
    cap = f'<figcaption>{e(caption)}</figcaption>' if caption else ""
    return f'<figure class="panel"><img src="{u(src)}" alt="{e(alt or caption)}" loading="lazy">{cap}</figure>'


def page_head(kicker, title, text, slug=None, actions=""):
    media = f'<div class="wrap">{panel_video(slug)}</div>' if slug else ""
    return f'<section class="phead"><div class="wrap">{label(kicker)}<h1>{title}</h1><p class="lede">{text}</p>{actions}</div>{media}</section>'


def film_head(slug, kicker, title, tagline, text, actions="", path=""):
    """Anduril style page opener: name and tagline over footage."""
    ans = f'<p class="lede answer">{e(ANSWERS[path])}</p>' if path in ANSWERS else ""
    return banner(slug, f'{label(kicker)}<h1>{title}</h1><p class="tagline">{e(tagline)}</p>{ans}<p class="lede">{text}</p>{actions}', "phero")


def data_table(rows):
    """A data table whose cells carry their column name, so it stacks as cards under 600px."""
    hd = "".join(f"<th>{e(c)}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" if i == 0 else f'<td data-l="{e(rows[0][i])}">{e(c)}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows[1:])
    return f'<div class="tw"><table class="data"><thead><tr>{hd}</tr></thead><tbody>{body}</tbody></table></div>'


def term_cmp(path):
    if path not in TERM_CMP:
        return ""
    h, a, rows, l = TERM_CMP[path]
    return f'<section class="hwtable termqa"><div class="wrap"><h2>{e(h)}</h2><p class="lede">{e(a)}</p>{data_table(rows)}<p class="lede"><a href="{u(l[1])}">{e(l[0])}</a></p></div></section>'


def term_qa(path):
    if path not in TERM_QA:
        return ""
    q, a, rows = TERM_QA[path]
    return f'<section class="hwtable termqa"><div class="wrap"><h2>{e(q)}</h2><p class="lede">{e(a)}</p>{data_table(rows)}</div></section>'


def pill(href, text, primary=False):
    return f'<a class="btn{"" if primary else " ghost"}" href="{href}">{e(text)}</a>'


def dev_url(p):
    return u("/hardware/" + p["slug"] + "/")


def product_card(p):
    img = p["images"][0][0] if p["images"] else None
    if img:
        media = f'<img src="{u("/assets/img/stock/" + img)}" alt="{e(p["images"][0][1])}" loading="lazy">'
    else:
        media = f'<img src="{u("/assets/video/" + p["film"] + ".jpg")}" alt="" loading="lazy">{video_tag(p["film"])}'
    cat = CBY[CAT_OF[p["slug"]]]["name"] if p["slug"] in CAT_OF else ""
    return f'''<a class="card prod" href="{dev_url(p)}">
<div class="cm">{media}</div>
<div class="cb"><div class="meta"><span class="mono">{e(cat)}</span></div>
<h3>{e(p["name"])}</h3><p class="kind">{e(TAGLINES.get(p["slug"], p["kind"]))}</p><p>{e(p["short"])}</p>
<span class="more">Deployment details <i>&rarr;</i></span></div></a>'''


def cat_card(c):
    n = len(c["devices"])
    count = f'{n} device{"s" if n != 1 else ""}' if n else "Self hosted software"
    return f'<a class="card cat" href="{u("/products/" + c["slug"] + "/")}"><div class="cm"><img src="{u("/assets/video/" + c["film"] + ".jpg")}" alt="" loading="lazy">{video_tag(c["film"])}</div><div class="cb"><span class="mono">{count}</span><h3>{e(c["name"])}</h3><p>{e(c["tag"])}</p><span class="more">Explore <i>&rarr;</i></span></div></a>'


def sol_card(s):
    return f'<a class="card sol" href="{u("/solutions/" + s["slug"] + "/")}"><div class="cm"><img src="{u("/assets/video/" + s["film"] + ".jpg")}" alt="" loading="lazy">{video_tag(s["film"])}</div><div class="cb"><h3>{e(s["name"])}</h3><p>{e(s["tag"])}</p><span class="more">See the solution <i>&rarr;</i></span></div></a>'


def ind_url(n):
    return u("/industries/" + IND_PAGES[n]["slug"] + "/") if n in IND_PAGES else u("/industries/") + "#" + slugify(n)


def ind_tile(n, f):
    return f'<a class="itile" href="{ind_url(n)}"><div class="cm"><img src="{u("/assets/video/" + f + ".jpg")}" alt="" loading="lazy">{video_tag(f)}</div><h3>{e(n)}</h3></a>'


OWN = [
    ("Design files", "Schematics, board layout and mechanical files. Yours to keep."),
    ("Bill of materials", "Every part with its maker and where it comes from."),
    ("Firmware and keys", "Source code and the signing keys, held by you."),
    ("Your choice of fab", "Build the next thousand wherever you trust."),
]


def own_strip():
    items = "".join(f'<div><span class="mono n">0{i + 1}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, (a, b) in enumerate(OWN))
    return f'<section class="own"><div class="wrap">{label("Designed by us. Owned by you.")}<div class="own4">{items}</div></div></section>'


def pillars():
    tiles = ""
    for i, (k, title, text, film, href) in enumerate(PILLARS):
        tiles += f'<a class="pillar" href="{u(href)}"><img src="{u("/assets/video/" + film + ".jpg")}" alt="" loading="{"eager" if i < 2 else "lazy"}">{video_tag(film)}<div class="pt"><span class="mono">0{i + 1}</span><h3>{e(title)}</h3><p>{e(text)}</p></div></a>'
    return f'<section class="pillars" id="pillars">{tiles}</section>'


def mosaic():
    order = [("fleet-vision-unit", "wide"), ("field-band", "tall"), ("vehicle-interface-module", ""), ("solar-relay", ""), ("site-camera", ""), ("patrol-gateway", ""), ("guide-hub", ""), ("charging-dock", "")]
    tiles = ""
    for slug, cls in order:
        p = PBY[slug]
        if p["images"]:
            media = f'<img src="{u("/assets/img/stock/" + p["images"][0][0])}" alt="" loading="lazy">'
        else:
            media = f'<img src="{u("/assets/video/" + p["film"] + ".jpg")}" alt="" loading="lazy">{video_tag(p["film"])}'
        if slug in ("fleet-vision-unit", "field-band"):
            media = f'<img src="{u("/assets/video/" + p["film"] + ".jpg")}" alt="" loading="lazy">{video_tag(p["film"])}'
        tiles += f'<a class="tile {cls}" href="{dev_url(p)}">{media}<div class="tt"><span class="cat">{e(CBY[CAT_OF[slug]]["name"])}</span><span class="name">{e(p["name"])}</span><span class="tag">{e(TAGLINES[slug])}</span></div></a>'
    cmd = f'<a class="tile wide cmd" href="{u("/products/command/")}"><img src="{u("/assets/video/net-cables.jpg")}" alt="" loading="lazy">{video_tag("net-cables")}<div class="tt"><span class="cat">Platform</span><span class="name">Command</span><span class="tag">The whole operation, inside your perimeter.</span></div></a>'
    return f'<section class="sec" style="border-top:0;padding-bottom:0"><div class="wrap"><div class="head">{label("Hardware")}<h2>Every device built inside your perimeter. Every one of them yours.</h2><div class="actions"><a class="btn ghost" href="{u("/hardware/choose/")}">Which device fits?</a><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div></div></div></section><section class="mosaic">{tiles}{cmd}</section>'


def platform_block(full=False):
    stack = "".join(f'<div><span class="mono">{n}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for n, a, b in PLATFORM)
    models = "".join(f'<div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in MODELS)
    head = f'<div class="head">{label("AI at the edge")}<h2>Hardware that runs the models where the work is.</h2>{"" if full else f"<a class=\'btn ghost\' href=\'{u("/platform/")}\'>The platform</a>"}<p class="lede">Vision models on the unit. Language models on your servers. One AI platform, built by our parent CodeNinja, designs the system, holds the object model, runs the models and keeps the memory, all inside your perimeter. The hardware is designed around what runs on it.</p></div>'
    return f'<section class="platform"><div class="wrap">{head}<div class="stack4">{stack}</div><div class="models">{models}</div></div></section>'


TERM_LINKS = [("Sovereign AI hardware", "/hardware/"), ("Edge AI devices", "/products/"), ("Air gapped AI", "/solutions/airgap/"), ("Edge AI camera", "/products/cameras/"), ("Sovereign edge AI", "/solutions/sovereignty/")]


def term_links():
    """Internal links in the locked terms' own words (routine/locked.json), below the first screen of home and platform."""
    return '<section class="jump"><div class="wrap"><span class="mono">Explore</span><div class="jumps">' + "".join(f'<a href="{u(h)}">{e(t)} <i>&rarr;</i></a>' for t, h in TERM_LINKS) + "</div></div></section>"


# ep30 (19 Dec 2026): GA4 28 days showed 0 views on the deep pages built by moves 7 to 12; the home page carries 85 of
# 100 views, so a second jump row under Explore links them in their own words. Revert: delete DEEP_LINKS and deep_links().
DEEP_LINKS = [("The device security review", "/security-review/"), ("Where the device sits, drawn", "/inside-the-control-network/"), ("The disconnected restart test", "/acceptance-test/"), ("Rail wayside, as a scene", "/wayside/"), ("Underground mines, portal to face", "/underground/"), ("One gate event, field by field", "/one-event/"), ("Airports, curb to perimeter", "/airports/"), ("Questions to put in your tender", "/tender-questions/"), ("The devices behind each CodeNinja design", "/designs/"), ("The device register, as a file", "/hardware/register/"), ("Deploy with us", "/deploy-with-us/")]


def deep_links():
    return '<section class="jump deep"><div class="wrap"><span class="mono">Before you deploy</span><div class="jumps">' + "".join(f'<a href="{u(h)}">{e(t)} <i>&rarr;</i></a>' for t, h in DEEP_LINKS) + "</div></div></section>"


def cta(title="Tell us what you need to sense, send or control.", film_slug="print-timelapse"):
    return banner(film_slug, f'{label("Deployments")}<h2>{e(title)}</h2><p class="lede">No catalogue prices. We start from your site, your vehicles and your rules, and scope the deployment.</p><div class="actions">{pill(u("/build/"), "Request a deployment", True)}{pill(u("/hardware/"), "See all hardware")}</div>', "cta")


def slugify(s):
    return "".join(c.lower() if c.isalnum() else "-" for c in s).strip("-").replace("--", "-")


def note_card(n):
    return f'<a class="card note" href="{u("/lab/" + n["slug"] + "/")}"><div class="cm"><img src="{u("/assets/video/" + n["film"] + ".jpg")}" alt="" loading="lazy"></div><div class="cb"><span class="mono">{e(n["date"])}</span><h3>{e(n["title"])}</h3><p>{e(n["sub"])}</p></div></a>'


# ---------------------------------------------------------------- pages


def home():
    hero = banner(
        "home-montage",
        f'<h1>{e(TAGLINE)}</h1><p class="lede">Hardware that runs vision and language models on the device, on a stack the customer owns outright. Commercial operations and national ones, from the Gulf, Pakistan and the United States.</p><div class="actions">{pill(u("/build/"), "Request a deployment", True)}{pill(u("/hardware/"), "All hardware")}</div>',
        "hero",
        hero=True,
    )
    why = split(
        "Why we exist",
        "The biggest threats now sit in the hardware.",
        "For a decade the fight over control was a software fight. It has moved down the stack. A camera on a truck, a band on a wrist, a relay on a pole: each carries chips, radios, firmware and now models that someone else chose, from a supply chain nobody in the room can see. We think any organisation that runs critical work should own its hardware the way it already owns its data. So we design the devices, run the models on them, and hand each customer the design files, the parts list and the keys.",
        panel_video("engineer-scope", "Every device is designed, tested and documented so the customer can build it again without us."),
        pill(u("/supply-chain/"), "How ownership works"),
        side="right",
    )
    sols = "".join(sol_card(s) for s in SOLUTIONS[:5])
    solsec = f'<section class="cards"><div class="wrap"><div class="head">{label("Solutions")}<h2>Sovereignty first. Then everything an operator is measured on.</h2><a class="btn ghost" href="{u("/solutions/")}">All solutions</a></div><div class="grid5">{sols}</div></div></section>'
    inds = "".join(ind_tile(n, f) for n, f, _, _ in INDUSTRIES)
    ind = f'<section class="cards"><div class="wrap"><div class="head">{label("Where it runs")}<h2>Commercial operations and national ones. The same stack.</h2><a class="btn ghost" href="{u("/industries/")}">All industries</a></div><div class="grid4">{inds}</div></div></section>'
    notes = "".join(note_card(n) for n in NOTES)
    lab = f'<section class="cards"><div class="wrap"><div class="head">{label("Design Lab")}<h2>We publish what we learn.</h2><a class="btn ghost" href="{u("/lab/")}">All notes</a></div><div class="grid3">{notes}</div></div></section>'
    hq = f'<section class="hq"><div class="wrap">{label("Headquarters")}<div class="grid2 even">{panel_video("riyadh-day", "Riyadh, Saudi Arabia. Design, customer engineering and field trials for the Gulf.")}{panel_video("dallas-sunset", "Dallas, Texas. Design, partners and supply for the United States.")}</div></div></section>'
    body = hero + pillars() + mosaic() + platform_block() + term_links() + deep_links() + why + own_strip() + solsec + ind + lab + hq + cta()
    page("/", "Arab American Instruments", "Arab American Instruments designs low power edge devices that run vision and language models on the device, for sovereign and air gapped operations. Riyadh and Dallas. You own the design and the supply chain.", body, "", [ld_org(), {"@context": "https://schema.org", "@type": "WebSite", "name": "Arab American Instruments", "url": SITE_URL + "/", "publisher": {"@id": ORG_ID}}])


def platform_page():
    head = film_head("net-cables", "AI platform", "AI at the edge.", "Vision on the device. Language on your servers. One stack, inside your perimeter.", "Our hardware is different because of what runs on it. The parent company's AI platform designs the system, holds the object model, runs the models and keeps the memory, with no cloud in the loop.", f'<div class="actions">{pill(u("/build/"), "Request a deployment", True)}{pill(u("/hardware/"), "All hardware")}</div>')
    body = (
        head
        + platform_block(full=True)
        + term_links()
        + split("On the device", "Vision models at full frame rate, on the unit.", "Driver state, road events, people and vehicles in zones, plates, helmets and vests. The models run on the hardware we design, tuned to the camera and the climate it operates in. Only the event and a short clip leave the unit, and only to where you say.", panel_video("dashcam-desert"), side="right")
        + split("On your servers", "A language model that knows your fleet.", "Command hosts a language model next to the fleet's own data. Ask which drivers were drowsy this week, which relay has been running on battery, where the missing band last reported. The answer comes from your perimeter and never leaves it.", panel_video("engineer-scope"), side="left")
        + split("Open weights, your hosting", "Models you hold, on hardware you own.", "Every model we ship runs from weights you hold, on devices and servers you own, signed with keys you keep. Updates arrive on your schedule, by your approval, or not at all.", panel_video("chip-macro"), side="right")
        + own_strip()
        + cta("Tell us what the devices should sense, report and decide.")
    )
    page("/platform/", "AI platform", "The AI platform behind Arab American Instruments hardware: vision models on the device, language models on your servers, built on CodeNinja's stack.", body, "/platform/")


def products():
    head = film_head("oasis-road", "Products", "One stack, inside your perimeter.", "Cameras, telematics, wearables, air gapped links and the platform they report to.", "Every device is built inside your perimeter and handed over whole. The models run on the hardware, the data stays on your site, and the design stays with you.", f'<div class="actions">{pill(u("/build/"), "Request a deployment", True)}{pill(u("/hardware/"), "See all hardware")}</div>', path="/products/")
    jump = '<section class="jump"><div class="wrap"><span class="mono">Explore the products</span><div class="jumps">' + "".join(f'<a href="#{c["slug"]}">{e(c["name"])} <i>&darr;</i></a>' for c in CATEGORIES) + f'<a href="{u("/hardware/choose/")}">Which device fits? <i>&rarr;</i></a><a href="{u("/hardware/")}">All hardware <i>&rarr;</i></a><a href="{u("/platform/")}">AI platform <i>&rarr;</i></a></div></div></section>'
    secs = ""
    for i, c in enumerate(CATEGORIES):
        devs = "".join(product_card(PBY[d]) for d in c["devices"])
        if c["slug"] == "command":
            devs = "".join(f'<div class="card flat"><div class="cb"><h3>{e(a)}</h3><p>{e(b)}</p></div></div>' for a, b in c["features"])
        secs += f'<div id="{c["slug"]}">' + split(f"0{i + 1} · {c['name']}", e(c["title"]), e(c["body"]), panel_video(c["film"]), pill(u("/products/" + c["slug"] + "/"), "Learn more"), side="right" if i % 2 == 0 else "left", cls="line") + f'<section class="cards tight"><div class="wrap"><div class="grid3">{devs}</div></div></section></div>'
    page("/products/", "Products", "Edge AI devices for air gapped sites: cameras, vehicle gateways, wearables and relays that run their models on the unit, reporting to Command on your servers.", head + jump + term_qa("/products/") + secs + own_strip() + term_faq("/products/") + cta(), "/products/", ld=ld_faq("/products/"))


def lab_section(path):
    slugs = LAB_FOR.get(path, [])
    return f'<section class="cards"><div class="wrap"><div class="head">{label("Design Lab")}<h2>Read before you choose.</h2><a class="btn ghost" href="{u("/lab/")}">All notes</a></div><div class="grid3">{"".join(note_card(n) for n in NOTES if n["slug"] in slugs)}</div></div></section>' if slugs else ""


def category_page(c):
    head = film_head(c["film"], f"Products · {c['name']}", e(c["name"]), c["title"], e(c["body"]), f'<div class="actions">{pill(u("/build/"), "Request a deployment", True)}{pill(u("/hardware/"), "All hardware")}{pill(u("/inside-the-control-network/"), "Where the device sits, drawn") if c["slug"] == "network" else ""}</div>', path=f"/products/{c['slug']}/")
    if c["devices"]:
        devs = "".join(product_card(PBY[d]) for d in c["devices"])
        devsec = f'<section class="cards"><div class="wrap"><div class="head">{label("Devices")}<h2>{e(c["name"])} hardware.</h2></div><div class="grid3">{devs}</div></div></section>'
    else:
        feats = "".join(f'<div class="card flat"><div class="cb"><h3>{e(a)}</h3><p>{e(b)}</p></div></div>' for a, b in c["features"])
        devsec = f'<section class="cards"><div class="wrap"><div class="head">{label("What Command does")}<h2>Everything the devices send, on one screen you host.</h2></div><div class="grid3">{feats}</div><p class="fine">Command is built around the devices\' own protocol and runs wherever you put it: a data centre, a site server, or a laptop in camp.</p></div></section>'
    sols = "".join(sol_card(SBY[s]) for s in c["outcomes"])
    solsec = f'<section class="cards"><div class="wrap"><div class="head">{label("Solutions")}<h2>What it is for.</h2></div><div class="grid3{' four' if sols.count('class="card sol"') == 4 else ''}">{sols}</div></div></section>'
    others = "".join(cat_card(o) for o in CATEGORIES if o["slug"] != c["slug"])
    more = f'<section class="cards"><div class="wrap"><div class="head">{label("The rest of the stack")}<h2>Works with</h2></div><div class="grid4">{others}</div></div></section>'
    labsec = lab_section(f"/products/{c['slug']}/")
    if c["slug"] == "cameras":
        devsec += f'<section class="detail"><div class="wrap"><p class="plink">See the record a camera sends: {one_event_link()}</p></div></section>'
    page(f"/products/{c['slug']}/", c["name"], c.get("desc", c["tag"]), head + term_qa(f"/products/{c['slug']}/") + devsec + labsec + solsec + term_cmp(f"/products/{c['slug']}/") + own_strip() + more + term_faq(f"/products/{c['slug']}/") + cta(), "/products/", ld=ld_faq(f"/products/{c['slug']}/"))


def hardware():
    head = film_head("smt-line", "All hardware", "Every device in the stack.", "Built inside your perimeter. Owned outright.", "Nothing here has a list price. Each deployment is scoped to where it will live and built for the customer who will own it.", f'<div class="actions">{pill(u("/build/"), "Request a deployment", True)}{pill(u("/hardware/choose/"), "Which device fits?")}</div>', path="/hardware/")
    rows = ""
    for c in CATEGORIES:
        for d in c["devices"]:
            if f'data-s="{d}"' in rows:
                continue
            p = PBY[d]
            spec = "; ".join(f"{a}: {b}" for a, b in p["specs"][:2])
            rows += f'<tr data-s="{d}"><td><a href="{dev_url(p)}"><b>{e(p["name"])}</b><br><span>{e(TAGLINES.get(d, p["kind"]))}</span></a></td><td data-l="Category">{e(c["name"])}</td><td class="specs" data-l="At a glance">{e(spec)}</td></tr>'
    table = f'<section class="hwtable"><div class="wrap"><div class="tw"><table class="data"><thead><tr><th>Device</th><th>Category</th><th>At a glance</th></tr></thead><tbody>{rows}</tbody></table></div><p class="plink">{register_link("Download every device as one row: the device register")}</p></div></section>'
    cards = "".join(product_card(p) for p in PRODUCTS)
    grid = f'<section class="cards"><div class="wrap"><div class="grid3">{cards}</div></div></section>'
    page("/hardware/", "All hardware", "Every Arab American Instruments device at a glance.", head + term_qa("/hardware/") + table + grid + lab_section("/hardware/") + own_strip() + term_faq("/hardware/") + cta(), "/products/", ld=ld_faq("/hardware/"))


def product_page(p):
    c = CBY[CAT_OF[p["slug"]]]
    actions = f'<div class="actions">{pill(u("/build/") + "?platform=" + p["slug"], "Request this deployment", True)}{pill(u("/hardware/"), "All hardware")}</div>'
    head = film_head(p["film"], f"{c['name']} · {p['kind']}", e(p["name"]), TAGLINES.get(p["slug"], ""), e(p["short"]), actions)
    gal = ""
    if p["images"]:
        figs = "".join(f'<figure class="panel"><img src="{u("/assets/img/stock/" + f)}" alt="{e(cp)}" loading="lazy"><figcaption>{e(cp)}</figcaption></figure>' for f, cp in p["images"])
        gal = f'<section class="gallery"><div class="gal">{figs}</div></section>'
    secs = "".join(f'<div class="feat">{"" if len(p["sections"]) == 1 else "<h3>" + e(h) + "</h3>"}<ul>{"".join("<li>" + e(i) + "</li>" for i in items)}</ul></div>' for h, items in p["sections"])
    specs = "".join(f"<tr><th>{e(a)}</th><td>{e(b)}</td></tr>" for a, b in p["specs"])
    pairs = "".join(product_card(PBY[s]) for s in p.get("pairs", []))
    sols = "".join(sol_card(s) for s in SOLUTIONS if p["slug"] in s["devices"])
    body = (
        head
        + gal
        + f'<section class="detail"><div class="wrap"><div class="cols"><div>{label("What it does")}<div class="feats">{secs}</div></div><aside>{label("At a glance")}<table class="spec">{specs}</table><p class="fine">Every unit is adapted to the customer, so the delivered configuration may differ.</p></aside></div></div></section>'
        + (f'<section class="cards"><div class="wrap"><div class="head">{label("Solutions")}<h2>What it is for.</h2></div><div class="grid3{' four' if sols.count('class="card sol"') == 4 else ''}">{sols}</div></div></section>' if sols else "")
        + own_strip()
        + (f'<section class="cards"><div class="wrap"><div class="head">{label("Works with")}<h2>Part of one stack.</h2></div><div class="grid3">{pairs}</div></div></section>' if pairs else "")
        + term_faq(f"/hardware/{p['slug']}/")
        + cta(f"Deploy {p['name']} inside your perimeter.")
    )
    url = f"{SITE_URL}/hardware/{p['slug']}/"
    img = SITE_URL + ("/assets/img/stock/" + p["images"][0][0] if p["images"] else f"/assets/video/{p['film']}.jpg")
    ld = [{"@context": "https://schema.org", "@type": "Product", "@id": url + "#product", "name": p["name"], "description": p["short"],
           "category": c["name"], "image": img, "url": url,
           "brand": {"@type": "Brand", "name": "Arab American Instruments"}, "manufacturer": {"@id": ORG_ID}}]
    ld += ld_faq(f"/hardware/{p['slug']}/") or []
    hd = f"{p['name']}: {p['short']}"
    if len(hd) > 160:
        hd = f"{p['name']}: {p['short'].split('. ')[0].rstrip('.')}."
    if len(hd) > 160:
        hd = hd[:hd.rfind(",", 0, 158)] + "."
    SEO_TITLES.setdefault(f"/hardware/{p['slug']}/", f"{p['name']}: {p['kind']}")
    page(f"/hardware/{p['slug']}/", p["name"], hd, body, "/products/", ld)


def solutions():
    head = film_head("truck-desert", "Solutions", "Sovereignty first.", "Then safety, security, records, cost and coverage, on hardware you own.", "The outcomes operators are measured on, delivered by devices that run their models on the unit and report to a platform you host.", f'<div class="actions">{pill(u("/build/"), "Request a deployment", True)}</div>', path="/solutions/")
    cards = "".join(sol_card(s) for s in SOLUTIONS)
    grid = f'<section class="cards"><div class="wrap"><div class="grid3">{cards}</div></div></section>'
    inds = "".join(ind_tile(n, f) for n, f, _, _ in INDUSTRIES)
    ind = f'<section class="cards"><div class="wrap"><div class="head">{label("Industries")}<h2>Where it runs.</h2><a class="btn ghost" href="{u("/industries/")}">All industries</a></div><div class="grid4">{inds}</div></div></section>'
    page("/solutions/", "Solutions", "Arab American Instruments solutions: sovereignty, air gapped operations, safety, security, compliance, efficiency and coverage.", head + grid + ind + own_strip() + cta(), "/solutions/")


def solution_page(s):
    head = film_head(s["film"], f"Solutions · {s['name']}", e(s["name"]), s["title"], e(s["body"]), f'<div class="actions">{pill(u("/build/"), "Request a deployment", True)}</div>', path=f"/solutions/{s['slug']}/")
    pts = "".join(f"<li>{e(x)}</li>" for x in s["points"])
    devs = "".join(product_card(PBY[d]) for d in s["devices"])
    ibys = {n: f for n, f, _, _ in INDUSTRIES}
    inds = "".join(ind_tile(n, ibys[n]) for n in s["industries"])
    body = (
        head
        + term_qa(f"/solutions/{s['slug']}/")
        + f'<section class="detail"><div class="wrap"><div class="cols"><div>{label("What you get")}<ul class="points">{pts}</ul></div><aside>{label("How it stays yours")}<p>The models run on the device. Events and clips go only where you send them. Command runs on your servers. The design files, the bill of materials and the keys are handed over at the end of the build.</p>{pill(u("/supply-chain/"), "How ownership works")}{pill(u("/lab/what-is-air-gapped-ai/"), "What is air gapped AI?") if s["slug"] == "airgap" else ""}{pill(u("/security-review/"), "The device security review") if s["slug"] in ("security", "airgap", "sovereignty") else ""}{pill(u("/inside-the-control-network/"), "Where the device sits, drawn") if s["slug"] == "airgap" else ""}{pill(u("/wayside/"), "One site as a scene: rail wayside") if s["slug"] == "airgap" else ""}{pill(u("/acceptance-test/"), "The disconnected restart test") if s["slug"] == "airgap" else ""}{pill(u("/underground/"), "No signal at all: underground mines") if s["slug"] == "airgap" else ""}</aside></div></div></section>'
        + f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>The devices behind it.</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid3">{devs}</div></div></section>'
        + f'<section class="cards"><div class="wrap"><div class="head">{label("Industries")}<h2>Where it runs.</h2></div><div class="grid3">{inds}</div></div></section>'
        + term_cmp(f"/solutions/{s['slug']}/")
        + term_faq(f"/solutions/{s['slug']}/")
        + cta()
    )
    page(f"/solutions/{s['slug']}/", s["name"], s["tag"], body, "/solutions/", ld=ld_faq(f"/solutions/{s['slug']}/"))


def industries():
    head = film_head("desert-drone", "Industries", "Where nothing may leave the perimeter.", "Commercial operations and national ones, on the same stack.", "We build for work that runs far from the network or must stay off it: fleets, crowds, energy, water, grids, ports and closed sites across the Gulf, Pakistan and the United States.")
    rows = ""
    for i, (n, f, d, ps) in enumerate(INDUSTRIES):
        links = "".join(f'<a href="{dev_url(PBY[s])}">{e(PBY[s]["name"])} <i>&rarr;</i></a>' for s in ps) or f'<a href="{u("/build/")}">Request a deployment <i>&rarr;</i></a>'
        if n in IND_PAGES:
            links = f'<a href="{ind_url(n)}">{e(IND_PAGES[n]["seo"])} <i>&rarr;</i></a>' + links
        if n == "Ports and supply chain":
            links = one_event_link("What a camera at the gate sends") + links
        rows += f'<div id="{slugify(n)}">' + split(f"0{i + 1}", e(n), e(d), panel_video(f), links, side="right" if i % 2 == 0 else "left", cls="line") + "</div>"
    page("/industries/", "Industries", "Edge AI devices by industry: fleets, crowd safety, energy, utilities, agriculture, government and critical sites, remote sites, telecom and ports.", head + rows + f'<section class="detail"><div class="wrap"><p class="plink">One site told as a scene: {wayside_link()}</p><p class="plink">One mine walked from portal to face: {underground_link()}</p><p class="plink">What a camera at a terminal gate sends: {one_event_link()}</p><p class="plink">An airport by network segment: {airports_link()}</p></div></section>' + cta(), "/solutions/")

    for n, f, d, ps in INDUSTRIES:
        if n in IND_PAGES:
            industry_page(n, f, IND_PAGES[n])


def industry_page(n, f, ip):
    path = f"/industries/{ip['slug']}/"
    q = ip["slug"].split("-")[0]
    actions = f'<div class="actions">{pill(u("/build/") + "?industry=" + q, "Request a deployment", True)}{pill(u("/industries/"), "All industries")}</div>'
    head = film_head(f, f"Industries · {n}", e(ip["seo"]), ip["tagline"], e(ip["job"]) + "<br><br>Built inside your perimeter. Owned outright.", actions)
    steps = "".join(f'<div class="card flat"><div class="cb"><h3>{e(a)}</h3><p>{e(b)}</p></div></div>' for a, b in ip["steps"])
    devs = "".join(product_card(PBY[d]) for d in ip["devices"])
    keeps = "".join(f"<li>{e(x)}</li>" for x in ip["keeps"])
    body = (
        head
        + f'<section class="cards"><div class="wrap"><div class="head">{label("How it runs")}<h2>From the yard to the line.</h2></div><div class="grid3">{steps}</div></div></section>'
        + f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>The devices behind it.</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid3">{devs}</div></div></section>'
        + f'<section class="detail"><div class="wrap"><div class="cols"><div>{label("What the operator keeps")}<ul class="points">{keeps}</ul></div><aside>{label("Built inside your perimeter")}<p>Every unit runs its models on site and keeps working with every link down. Nothing depends on a service outside the operator&rsquo;s network.</p>{pill(u("/solutions/airgap/"), "Air gapped AI")}{pill(u("/supply-chain/"), "How ownership works")}{pill(u("/inside-the-control-network/"), "Where the device sits, drawn") + pill(u("/tender-questions/"), "Questions to put in your tender") if ip["slug"] == "utilities-and-grid" else ""}</aside></div></div></section>'
        + own_strip()
        + term_faq(path)
        + lab_section(path)
        + cta("Deploy inspection inside your perimeter.")
    )
    SEO_TITLES.setdefault(path, ip["seo"])
    page(path, n, ip["desc"], body, "/solutions/", ld=ld_faq(path))


def country_page(slug, c):
    path = f"/{slug}/"
    q = "?country=" + c["code"] + ("&origin=" + c["origin"] if c.get("origin") else "")
    actions = f'<div class="actions">{pill(u("/build/") + q, "Request a deployment", True)}{pill(u("/hardware/"), "All hardware")}</div>'
    head = film_head(c["film"], f"Deployments · {c['name']}", e(c["seo"]), c["tagline"], e(c["lede"]) + "<br><br>Built inside your perimeter. Owned outright.", actions)
    devs = "".join(product_card(PBY[d]) for d in c["devices"])
    stays = "".join(f"<li>{e(x)}</li>" for x in c["stays"])
    links = "".join(pill(u(h), t) for t, h in c["links"])
    st, sh = c["sister"]
    body = (
        head
        + f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>{e(c["devices_h"])}</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid4 devs">{devs}</div></div></section>'
        + f'<section class="detail"><div class="wrap"><div class="cols"><div>{label(c["stays_label"])}<ul class="points">{stays}</ul></div><aside>{label(c["from_label"])}<p>{e(c["from_text"])}</p><div class="actions">{links}</div><p>{pilot_link()}</p><p><a href="{sh}">{e(st)} <i>&rarr;</i></a></p>{"".join(f'<p><a href="{c["sister2"][1]}">{e(c["sister2"][0])} <i>&rarr;</i></a></p>' for _ in [0] if c.get("sister2"))}</aside></div></div></section>'
        + own_strip()
        + term_faq(path)
        + cta(f"Deploy inside your perimeter in {c['name']}.")
    )
    SEO_TITLES.setdefault(path, c["seo"])
    page(path, c["name"], c["desc"], body, "/about/", ld=ld_faq(path))


def lab():
    head = film_head("smt-line", "Design Lab", "We publish what we learn.", "Engineering notes from Arab American Instruments.", "The decisions behind our devices, the numbers behind our links, and the tradeoffs we weighed. Our customers own their designs; the method we share with everyone.")
    notes = "".join(note_card(n) for n in NOTES)
    page("/lab/", "Design Lab", "Notes from the Arab American Instruments Design Lab on edge hardware, mesh links, vehicle data and air gapped AI.", head + f'<section class="cards"><div class="wrap"><div class="grid3">{notes}</div></div></section>' + cta(), "/lab/")
    for n in NOTES:
        out = ""
        for kind, val in n["body"]:
            if kind == "p":
                out += f"<p>{e(val)}</p>"
            elif kind == "h":
                out += f"<h2>{e(val)}</h2>"
            elif kind == "links":
                out += '<p class="plinks">' + "".join(f'<a href="{u(h)}">{e(t)} <i>&rarr;</i></a>' for t, h in val) + "</p>"
            elif kind == "table":
                out += data_table(val)
        head = film_head(n["film"], f"Design Lab · {n['date']}", e(n["title"]), "", e(n["sub"]))
        art = f'<article class="article paper"><div class="wrap narrow">{out}<p class="byline mono">Design Lab, Arab American Instruments</p></div></article>'
        url = f"{SITE_URL}/lab/{n['slug']}/"
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": n["title"], "description": n["sub"],
               "datePublished": iso_date(n["date"]), "dateModified": iso_date(n["date"]), "image": f"{SITE_URL}/assets/video/{n['film']}.jpg",
               "mainEntityOfPage": url, "author": {"@type": "Organization", "@id": ORG_ID, "name": "Arab American Instruments", "url": SITE_URL + "/"},
               "publisher": {"@id": ORG_ID}}]
        i = NOTES.index(n)
        more = "".join(note_card(NOTES[(i + k) % len(NOTES)]) for k in (1, 2, 3))  # ep28: a note no longer ends in a dead end
        nxt = f'<section class="cards morenotes"><div class="wrap"><div class="head">{label("Design Lab")}<h2>Keep reading.</h2><a class="btn ghost" href="{u("/lab/")}">All notes</a></div><div class="grid3">{more}</div></div></section>'
        page(f"/lab/{n['slug']}/", n["title"], n["sub"], head + art + nxt + cta(), "/lab/", ld)


STEPS = [
    ("Requirement", "What must be sensed, sent or controlled, where, for how long, and what may never leave the site."),
    ("Reference design", "We start from the closest platform and show you the tradeoffs: battery, range, size, cost."),
    ("Your board", "We adapt the schematic, layout and shell to your vehicles, your climate and your rules."),
    ("Pilot run", "A small batch built and tested with you, with every part traced to its maker."),
    ("Field trial", "Units in the field, measured against the targets we set together."),
    ("Handover", "Design files, bill of materials, firmware source and keys. Build the rest wherever you trust."),
]


TERM_FAQ["/supply-chain/"] = ("Questions about owning your hardware supply chain", [
    ("What does it mean to own your hardware supply chain?", "You hold the design files, the bill of materials, the firmware source and the signing keys, so you can build, audit and update the device with any manufacturer you trust.", ("The ninety day pilot and the handover", "/pilot/")),
    ("Can we trace where every part comes from?", "Yes. The bill of materials handed over with every device names the maker of every part and where it was made, so your security team can audit the device the way it audits code.", ("The device security review", "/security-review/")),
    ("Who can build the next units?", "Any qualified manufacturer you choose, in the Gulf, in Pakistan, in the United States or anywhere else you trust. Nothing ties the next thousand units to us.", ("Request a deployment", "/build/")),
])


def supply():
    head = film_head("terminal-timelapse", "Supply chain", "Own the stack, down to the part.", "Design, parts, firmware, keys. Handed over whole.", "Most edge devices arrive as sealed boxes from a supply chain you cannot see. Ours arrive with their design, their parts list and their keys.")
    steps = STEPS
    st = "".join(f'<li><span class="mono n">0{i + 1}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>' for i, (a, b) in enumerate(steps))
    body = (
        head
        + split("How we work", "We own the design. You own the supply chain.", "We are a technology company that owns its hardware designs. We keep and improve our reference designs, publish what we learn in the Design Lab, and for each customer we build a purpose built device on top of them. When the work is done, the customer holds everything needed to build it again without us.", panel_video("engineer-scope"), side="right")
        + f'<section class="steps"><div class="wrap">{label("Six steps")}<ol>{st}</ol><p class="plink">{pilot_link("See the first ninety days of a deployment, week by week")}</p></div></section>'
        + own_strip()
        + split("Built where you trust", "Your fab, your line, your country.", "After the pilot, the next thousand units can be built by any qualified manufacturer you choose, in the Gulf, in Pakistan, in the United States or anywhere else you trust.", panel_video("robot-lab"), side="left")
        + split("Traceable by default", "Every part with its maker and its origin.", "Each bill of materials we hand over names the maker of every part and where it was made, so your security team can audit the device the way it audits code.", panel_video("chip-macro"), side="right")
        + term_faq("/supply-chain/")
        + cta()
    )
    page("/supply-chain/", "Supply chain", "How Arab American Instruments hands customers their design files, parts list, firmware and keys so they own their hardware supply chain.", body, "/supply-chain/", ld=ld_faq("/supply-chain/"))


LEADERS = [
    {"slug": "muhammad-umar-bilal", "name": "Muhammad Umar", "title": "Founder",
     "bio": "Muhammad Umar is a founder of Arab American Instruments and one of the co-founders of CodeNinja, the parent company of Arab American Instruments. He works on Hyper Ontologies, the memory and interpretability layer underneath CodeNinja's enterprise AI deployments, and is the author of the Own the Loop research series.",
     "link": "https://www.linkedin.com/in/muhammadumargiki/"},
    {"slug": "mukhtar-ahmad-baig", "name": "Mukhtar Ahmad Baig", "title": "Co-Founder and Chief Executive Officer",
     "bio": "Mr. Baig is the Chief Executive Officer of Arab American Instruments and one of the co-founders of CodeNinja, its parent company, where he holds the same office. He leads the company's direction, its relationships with governments and enterprises in the Gulf and the United States, and the growth of the group's hardware business.",
     "link": "https://www.linkedin.com/in/mukhtarahmadbaig/"},
    {"slug": "adil-khalil", "name": "Adil Khalil", "title": "Co-Founder and Chief Technology Officer",
     "bio": "Mr. Khalil is the Chief Technology Officer of Arab American Instruments and one of the co-founders of CodeNinja, its parent company, where he holds the same office. He leads the engineering behind the devices, from schematic and firmware to the models that run on them, and their deployment inside the customer's perimeter.",
     "link": "https://www.linkedin.com/in/adilkhalil/"},
    {"slug": "ibrar-hussain", "name": "Ibrar Hussain", "title": "Co-Founder and Chief Product Officer",
     "bio": "Mr. Hussain is the Chief Product Officer of Arab American Instruments and one of the co-founders of CodeNinja, its parent company, where he holds the same office. He leads the product line and the roadmap of the devices, from a single pilot to a national fleet, and the experience of the teams who operate them.",
     "link": "https://pk.linkedin.com/in/helloibrar"},
]

BOARD = [
    {"slug": "ahsan-jamil", "name": "Ahsan Jamil", "title": "Board Member. Managing General Partner, sAi Venture Capital",
     "bio": "Mr. Jamil is the Managing General Partner of sAi Venture Capital, a Lahore based technology venture investor backing frontier technology companies that serve large global enterprises. He joined the CodeNinja board in December 2023, when sAi led the company's investment round.",
     "link": "https://saiventurecap.com/our-team/"},
]

ABOUT_FAQ = [
    ("What is Arab American Instruments?", "Arab American Instruments is a technology company headquartered in Riyadh and Dallas. It builds low power edge devices for sensing, satellite links and real time control that run vision and language models inside the customer's perimeter."),
    ("Who owns Arab American Instruments?", "Arab American Instruments is a fully owned subsidiary of CodeNinja. The AI platform on its devices is CodeNinja's: Praxis, Hyper Ontology, Hyper Pragma and Hyper Engram."),
    ("Where does Arab American Instruments work?", "From Riyadh and Dallas, with teams across the Gulf, Pakistan and the United States, for commercial and national buyers."),
    ("What does Arab American Instruments offer?", "Edge AI devices for fleets, people and sites: the Fleet Vision Unit, Vehicle Interface Module, Field Band, Guide Hub, Patrol Gateway, Solar Relay, Charging Dock and Site Camera, deployed inside your perimeter and owned outright."),
]

MISSION = [
    "The most important assets of nation states, governments and enterprises, our national institutions, our energy grids, our border controls, our oil and gas facilities, all exist in the physical world. Every one of them is now watched, connected and controlled by hardware: cameras, gateways, radios and controllers, and the models that run on them.",
    "While we are passionate about instrumenting all this physical infrastructure, we cannot simply outsource the devices it runs on to one or two extremely centralised hardware vendors, with sealed firmware and supply chains nobody in the room can see. The only way to defend these institutions and this critical infrastructure is to own the hardware stack: the design, the parts, the firmware, the models and the keys.",
    "And that is the mission of Arab American Instruments.",
]


def about():
    head = film_head("alula", "About", "A technology company for sovereign hardware.", "Riyadh. Dallas. One stack.", e(TAGLINE))
    mission = '<section class="mission paper"><div class="wrap"><div class="mgrid">' + label("Our mission") + '<div>' + "".join(f'<p class="stmt">{e(x)}</p>' for x in MISSION) + '</div></div></div></section>'
    rows = ""
    for i, L in enumerate(LEADERS):
        fig = f'<figure><img src="{u("/assets/img/team/" + L["slug"] + ".jpg")}" alt="{e(L["name"])}" loading="lazy" width="900" height="750"></figure>'
        pan = f'<div class="lpanel"><h3>{e(L["name"])}</h3><p class="role">{e(L["title"])}</p><p class="bio">{e(L["bio"])}</p><a class="in" href="{L["link"]}" rel="noopener" target="_blank">LinkedIn</a></div>'
        rows += f'<div class="leader{" flip" if i % 2 else ""}">{fig}{pan}</div>'
    team = f'<section class="team"><div class="wrap"><div class="head">{label("Founding team")}</div>{rows}</div></section>'
    brows = ""
    for L in BOARD:
        fig = f'<figure><img src="{u("/assets/img/team/" + L["slug"] + ".jpg")}" alt="{e(L["name"])}" loading="lazy" width="900" height="750"></figure>'
        pan = f'<div class="lpanel"><h3>{e(L["name"])}</h3><p class="role">{e(L["title"])}</p><p class="bio">{e(L["bio"])}</p><a class="in" href="{L["link"]}" rel="noopener" target="_blank">sAi Venture Capital</a></div>'
        brows += f'<div class="leader">{fig}{pan}</div>'
    board = f'<section class="team"><div class="wrap"><div class="head">{label("Board")}<h2>Backed by sAi Venture Capital.</h2><p class="lede">sAi Venture Capital led CodeNinja\'s investment round in December 2023 and holds a seat on the board.</p></div>{brows}</div></section>'
    faq_html = "".join(f'<div class="qa"><h2>{e(q)}</h2><p class="lede">{e(a)}</p></div>' for q, a in ABOUT_FAQ)
    faq = f'<section class="faq"><div class="wrap">{label("In brief")}{faq_html}<p class="plink"><a href="{u("/profile/")}">Read the company profile</a> or <a href="{u(PROFILE_PDF)}" download>download it as a PDF</a>.</p><p class="plink">{partner_link()}</p><p class="plink">{designs_link()}</p></div></section>'
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ABOUT_FAQ]}
    body = (
        head
        + faq
        + mission
        + split("What we do", "Purpose built hardware that runs AI, owned by the customer.", "We design edge devices for sensing, satellite and mesh links, and real time control, run vision and language models on them, and deploy them inside the perimeter so that the customer owns the design and the supply chain, not us and not anyone else. We keep reference designs, publish what we learn, and build for each customer from a single pilot to a national fleet.", panel_img("/assets/img/stock/technician-solder.jpg", "Schematic, layout, firmware, models and shell under one roof."), side="right")
        + team
        + board
        + f'<section class="hq"><div class="wrap">{label("Headquarters")}<div class="grid2 even">{panel_video("riyadh-day", "Riyadh, Saudi Arabia")}{panel_video("dallas-sunset", "Dallas, Texas, United States")}</div></div></section>'
        + split("Ownership", "A fully owned subsidiary of CodeNinja.", "Arab American Instruments brings hardware into the CodeNinja group, alongside its work on sovereign AI systems for governments and enterprises. The AI platform that runs on our devices is CodeNinja\'s.", panel_video("engineer-scope"), side="right")
        + cta()
    )
    page("/about/", "About", "Arab American Instruments is a technology company in Riyadh and Dallas that builds sovereign edge AI devices. A fully owned subsidiary of CodeNinja.", body, "/about/", [ld_org(), ld_faq])


# Move 5 (ep22 proposed, ep23 built, 12 Dec 2026): the company profile at /profile/, the first AAI page that is also a
# file. Built only from data already on the site; routine/profile_pdf.sh renders PROFILE_PDF from it at push time.
# Revert: git revert the ep23 commit.
PROFILE_PDF = "/assets/arab-american-instruments-profile.pdf"


def profile_page():
    def sec(n, title, inner):
        return f'<section class="psec"><div class="pnum mono">{n}</div><div class="pbody"><h2>{e(title)}</h2>{inner}</div></section>'
    who = "".join(f'<p>{e(a)}</p>' for _, a in ABOUT_FAQ[:3])
    mission = "".join(f'<p>{e(x)}</p>' for x in MISSION)
    hq = ('<div class="pcols"><div><h3>Riyadh, Saudi Arabia</h3><p>Headquarters for the Kingdom and the Gulf.</p></div>'
          '<div><h3>Dallas, Texas, United States</h3><p>Headquarters for the United States.</p></div></div>'
          '<p>Teams work from the Gulf, Pakistan and the United States, for commercial and national buyers.</p>')
    devs = "".join(f'<tr><td><strong>{e(p["name"])}</strong><br><span class="pk">{e(p["kind"])}</span></td><td>{e(p["short"])}</td></tr>' for p in PRODUCTS)
    devices = f'<p>Eight devices, deployed inside your perimeter and owned outright. Every one runs its models on the unit or on your own servers.</p><table class="ptab">{devs}</table>'
    plat = "".join(f'<div><span class="mono">{n}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for n, a, b in PLATFORM)
    models = "".join(f'<div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in MODELS)
    platform = f'<p>Vision models run on the unit and language models on your servers. One AI platform, built by our parent CodeNinja, designs the system, holds the object model, runs the models and keeps the memory, all inside your perimeter.</p><div class="pcols four">{plat}</div><div class="pcols">{models}</div>'
    own = '<div class="pcols four">' + "".join(f'<div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in OWN) + '</div>'
    steps = '<ol class="psteps">' + "".join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in STEPS) + '</ol>' + f'<p>The first ninety days are set out week by week at <a href="{u("/pilot/")}">{SITE_URL}/pilot/</a>.</p>'
    req = (f'<p>Every deployment is scoped to the site it will run on, so nothing here has a list price. Send the outline of what must be sensed, sent or controlled and an engineer replies with questions, a deployment outline and a plan for a pilot. The questions a security team asks before a device may enter a site are answered in <a href="{u("/security-review/")}">the device security review</a>.</p>'
           f'<p class="pcontact"><a href="{u("/build/")}">{SITE_URL}/build/</a><br><a href="mailto:{CONTACT}">{CONTACT}</a></p>')
    body = (
        f'<section class="phead"><div class="wrap">{label("Company profile")}<h1>Arab American Instruments company profile.</h1>'
        f'<p class="lede">Who we are, where we work, the devices and the platform, what the operator owns and how a deployment is scoped. One document, written to be sent on.</p>'
        f'<div class="actions"><a class="btn" href="{u(PROFILE_PDF)}" download>Download the PDF</a><a class="btn ghost noprint" href="#" onclick="window.print();return false">Print or save as PDF</a></div></div></section>'
        f'<article class="profile paper"><div class="wrap">'
        f'<div class="pmast"><span>{MARK}</span><div><strong>Arab American Instruments</strong><br>{e(TAGLINE)}</div><div class="pdate mono">Company profile. {profile_date()}</div></div>'
        + sec("01", "Who we are", who)
        + sec("02", "Our mission", mission)
        + sec("03", "Headquarters", hq)
        + sec("04", "The devices", devices)
        + sec("05", "The platform", platform)
        + sec("06", "What the operator owns", own)
        + sec("07", "How a deployment is scoped", steps)
        + sec("08", "Request a deployment", req)
        + f'<p class="pfoot mono">Arab American Instruments is a fully owned subsidiary of CodeNinja. {SITE_URL}/</p>'
        f'</div></article>'
        + cta()
    )
    page("/profile/", "Arab American Instruments company profile", "The company profile of Arab American Instruments: who we are, Riyadh and Dallas, the eight edge AI devices, the platform, what the operator owns and how a deployment is scoped. Also a PDF.", body, "/about/")


# Move 6 (ep23 proposed, ep24 built, 13 Dec 2026): /pilot/, the first AAI page organised by time. The ninety day device
# pilot week by week, from STEPS, OWN and the request form quantities. Revert: git revert the ep24 commit.
PILOT_Q = "?qty=pilot&timeline=pilot"
PILOT = [
    ("Weeks 1 to 2", "Requirement", "We sit with the team that will run the devices and write down what must be sensed, sent or controlled, where, for how long, and what may never leave the site.", "A written requirement, and the targets the field trial will be measured against."),
    ("Weeks 3 to 4", "Reference design", "We start from the closest device in our range and show you the tradeoffs: battery, range and size. Then we adapt the device and its shell to your vehicles, your climate and your rules.", "The device chosen, the tradeoffs on one page, and the plan for the pilot batch."),
    ("Weeks 5 to 8", "Pilot batch", "A batch of 10 to 100 units is built and tested with you, with every part traced to its maker.", "Working units on your bench, and a parts list that names the maker and origin of every part."),
    ("Weeks 9 to 12", "Field trial", "The units go to your site, your vehicles or your crews, and are measured against the targets we set together.", "A reading against each target every week, from the first unit in the field to the last."),
    ("Week 12", "Handover and the decision", "You receive the design files, the bill of materials, the firmware source and the keys. Then you decide on the next thousand units, built wherever you trust.", "Everything needed to build the device again without us."),
]
TERM_FAQ["/pilot/"] = ("Questions about the ninety day pilot", [
    ("How many units are in a pilot?", "A pilot batch is 10 to 100 units, enough to cover one site, one route or one crew and to measure the result. Under 10 units is a prototype, and the request form takes either.", ("Request this pilot", "/build/" + PILOT_Q)),
    ("What if the site has no network?", "The pilot runs the same way. Every device runs its models on the unit and keeps its records there, and a Patrol Gateway or a Solar Relay carries events over a radio you own.", ("Air gapped AI", "/solutions/airgap/")),
    ("Who owns the result of the pilot?", "You do. At week 12 you hold the design files, the bill of materials, the firmware source and the signing keys, and you can build the next thousand units with any manufacturer you trust.", ("How the handover works", "/supply-chain/")),
])


def pilot_link(text="See the ninety day pilot, week by week"):
    return f'<a href="{u("/pilot/")}">{e(text)} <i>&rarr;</i></a>'


def pilot_page():
    path = "/pilot/"
    actions = f'<div class="actions">{pill(u("/build/") + PILOT_Q, "Request this pilot", True)}{pill(u("/hardware/choose/"), "Which device fits")}</div>'
    head = film_head("robot-lab", "Deployments · The first ninety days", "The ninety day device pilot, week by week.", "Twelve weeks from a written requirement to units in the field.", "A pilot is a small batch of one device, built for your site and measured there against targets we set together. At the end you hold the design, the parts list and the keys.<br><br>Built inside your perimeter. Owned outright.", actions)
    rows = "".join(f'<li><div class="pw mono">{e(w)}</div><div class="pd"><h3>{e(t)}</h3><p>{e(a)}</p></div><div class="ps"><span class="mono">What you see</span><p>{e(b)}</p></div></li>' for w, t, a, b in PILOT)
    plan = (f'<section class="pilot paper"><div class="wrap">{label("Week by week")}<h2>Five stages. One decision at the end.</h2>'
            f'<ol class="ptime">{rows}</ol>'
            f'<div class="actions"><a class="btn" href="{u("/build/") + PILOT_Q}">Request this pilot</a><a class="btn ghost" href="{u("/profile/")}">Company profile</a><a class="btn ghost" href="{u("/security-review/")}">Security review</a></div><p class="plink">{accept_link("Weeks 9 to 12: the acceptance test your team runs")}</p><p class="plink">{partner_link("Deploying for a client? Run the pilot with us")}</p></div></section>')
    hold = "".join(f'<div><span class="mono n">0{i + 1}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>' for i, (a, b) in enumerate(OWN))
    own = f'<section class="own"><div class="wrap">{label("What you hold at week 12")}<div class="own4">{hold}</div></div></section>'
    body = head + plan + own + term_faq(path) + cta("Start with ninety days.", "print-timelapse")
    page(path, "The ninety day device pilot, week by week", "The ninety day edge AI device pilot, week by week: requirement, reference design, a pilot batch of 10 to 100 units, field trial and handover.", body, "/supply-chain/", ld=ld_faq(path))


# Move 7 (ep24 proposed, ep25 built, 14 Dec 2026): /security-review/, the first AAI page written for the reviewer who can
# veto a purchase. Ten questions a security team asks before a device may enter a site, each answered only from copy
# already on the site, in the paper layout of /profile/, rendered to REVIEW_PDF at push time. Revert: git revert the ep25 commit.
REVIEW_PDF = "/assets/arab-american-instruments-security-review.pdf"
REVIEW_SISTER = "https://codeatoms.ai/critical-infrastructure-cybersecurity/"
REVIEW = [
    ("What leaves the site?",
     "Only what you send. Over public cellular or satellite the devices send events and short clips, and the video stays on the unit. On a private network they report to Command on your own servers, and nothing crosses to a public carrier.",
     ("Where the device sits, drawn", "/inside-the-control-network/")),
    ("Where do the models run?",
     "Vision models run on the unit at full frame rate. Language models run with Command on your own servers. Both stay inside your perimeter, with no outbound connection.",
     ("The platform", "/platform/")),
    ("Whose models are they, and can we read the weights?",
     "They are open weight vision and language models that you host. Every model we ship runs from weights you hold, on hardware you own, so your team can inspect them the way it inspects code.",
     ("Sovereign edge AI", "/solutions/sovereignty/")),
    ("Who can change a model or push an update?",
     "Only you. Updates are carried in, checked and signed by your own team, and a unit accepts a new model only with your approval. There is no vendor update path you did not approve.",
     ("How updates reach an air gapped device", "/solutions/airgap/")),
    ("Who holds the signing keys?",
     "You do. The firmware source and the signing keys are handed over with the device and held by your own team. Every message between devices and Command is encrypted end to end.",
     ("What the operator owns", "/supply-chain/")),
    ("What happens with every link down?",
     "Each device carries its own model and keeps deciding. It stores what it sees on the unit and forwards it when a link you own returns. Nothing is lost and nothing is sent elsewhere.",
     ("Coverage off the network", "/solutions/coverage/")),
    ("Can it run with no network at all?",
     "Yes. With no link at all, each device keeps its records on the unit, and a Patrol Gateway or a Solar Relay carries events over a radio you own. The uplink exists only where you decide.",
     ("Which device fits a site with no link", "/hardware/choose/")),
    ("Where does each part come from?",
     "The bill of materials handed over with every device names the maker of every part and where it was made, so your security team can audit the device the way it audits code.",
     ("Supply chain", "/supply-chain/")),
    ("What do we hold if the supplier is no longer there?",
     "Everything needed to build and run the device without us: the design files, the bill of materials, the firmware source and the keys. No subscription, no cloud dependency, no remote kill switch. The next thousand units can be built by any manufacturer you trust.",
     ("The ninety day pilot and the handover", "/pilot/")),
    ("Can every model be US origin?",
     "Yes. For buyers whose rules require it, every model on every device is a US origin open weight model, hosted on your own servers in the United States.",
     ("Edge AI devices in the United States", "/united-states/")),
]
TERM_FAQ["/security-review/"] = ("Edge AI device security review", [(q, a, l) for q, a, l in REVIEW])


def review_link(text="Read the device security review"):
    return f'<a href="{u("/security-review/")}">{e(text)} <i>&rarr;</i></a>'


def review_page():
    path = "/security-review/"
    rows = "".join(
        f'<section class="psec"><div class="pnum mono">{i + 1:02d}</div><div class="pbody"><h2>{e(q)}</h2><p>{e(a)}</p>'
        f'<p class="plink"><a href="{u(l[1])}">{e(l[0])}</a></p></div></section>' for i, (q, a, l) in enumerate(REVIEW))
    body = (
        f'<section class="phead"><div class="wrap">{label("Security review")}<h1>Edge AI device security review: ten questions answered.</h1>'
        f'<p class="lede">Written for the security team that reviews a device before it may enter a site: what leaves, where the models run, who signs an update, who holds the keys, what happens with every link down, where each part comes from and what you hold at the end. Each answer is the standing position of Arab American Instruments, stated on this site.<br><br>Built inside your perimeter. Owned outright.</p>'
        f'<div class="actions"><a class="btn" href="{u(REVIEW_PDF)}" download>Download the PDF</a><a class="btn ghost noprint" href="#" onclick="window.print();return false">Print or save as PDF</a></div></div></section>'
        f'<article class="profile review paper"><div class="wrap">'
        f'<div class="pmast"><span>{MARK}</span><div><strong>Arab American Instruments</strong><br>{e(TAGLINE)}</div><div class="pdate mono">Device security review. {profile_date()}</div></div>'
        + rows
        + f'<section class="psec"><div class="pnum mono">&nbsp;</div><div class="pbody"><h2>Next</h2>'
        f'<p>Send the outline of what must be sensed, sent or controlled and an engineer replies with questions, a deployment outline and a plan for a pilot. The first ninety days are set out week by week at <a href="{u("/pilot/")}">{SITE_URL}/pilot/</a>. Your team can check these answers itself with <a href="{u("/acceptance-test/")}">the disconnected restart test</a>. Where the device sits between the field equipment, the link you own and Command is drawn on <a href="{u("/inside-the-control-network/")}">one page</a>. The questions behind this review, ready to paste into a tender, are on <a href="{u("/tender-questions/")}">one page you can copy from</a>. '
        f'The software side of this review, for critical infrastructure operators, is the critical infrastructure cybersecurity page on <a href="{REVIEW_SISTER}">codeatoms.ai</a>.</p>'
        f'<p class="pcontact"><a href="{u("/build/")}">{SITE_URL}/build/</a><br><a href="mailto:{CONTACT}">{CONTACT}</a></p></div></section>'
        f'<p class="pfoot mono">Arab American Instruments is a fully owned subsidiary of CodeNinja. {SITE_URL}/</p>'
        f'</div></article>'
        f'<section class="detail"><div class="wrap"><div class="actions"><a class="btn" href="{u("/build/")}">Request a deployment</a><a class="btn ghost" href="{u("/pilot/")}">See the ninety day pilot</a><a class="btn ghost" href="{u("/profile/")}">Company profile</a></div></div></section>'
        + cta("Bring this review to your security team.", "print-timelapse")
    )
    page(path, "Edge AI device security review: ten questions answered", "The security review of an edge AI device, answered in advance: what leaves the site, where the models run, who signs updates, who holds the keys, what runs with every link down. Also a PDF.", body, "/solutions/", ld=ld_faq(path))


# Move 11 (ep28 proposed, ep29 built, 18 Dec 2026): /acceptance-test/, the first AAI page a buyer runs rather than reads.
# Six checks a site team carries out on its own bench or site, each written only from claims already on the site
# (REVIEW, LINK_NOTE, OWN, the wayside scene and FAQ), with a printed Pass and Fail box and a line for the date and the
# tester; rendered to ACCEPT_PDF at push time by routine/profile_pdf.sh. Revert: git revert the ep29 commit.
ACCEPT_PDF = "/assets/arab-american-instruments-acceptance-test.pdf"
ACCEPT = [
    ("Pull every uplink.",
     "Disconnect every link the unit has: cellular, satellite, radio and wired. Leave it running at the site or on the bench for as long as your team decides.",
     "The unit keeps deciding on its own model. It stores what it sees on the unit. Nothing is lost.",
     ("What happens with every link down", "/security-review/")),
    ("Power cycle the unit with no link.",
     "With every link still pulled, switch the unit off at the supply and on again.",
     "The unit comes back on the model it carries and resumes deciding, with what it stored before still on the unit. It needs no outside service to start.",
     ("Coverage off the network", "/solutions/coverage/")),
    ("Replay the recording from the unit.",
     "Still with no link, open what the unit recorded during checks one and two, from the unit itself.",
     "The video and the events are on the unit, in order, and replay there. Nothing had to leave the site to be kept.",
     ("Where the device sits, drawn", "/inside-the-control-network/")),
    ("Restore the link you own.",
     "Reconnect only your own link, such as your radio or your private network, and watch what arrives at Command on your servers.",
     "The stored events forward to Command over your link. Watch your own network edge while it happens: nothing was sent anywhere else.",
     ("What leaves the site", "/security-review/")),
    ("Switch the device off.",
     "Turn the unit off for good and let the site carry on its normal work.",
     "The site runs as before. The device watches and reports beside your equipment and is never in the control path, so your own systems keep working without it.",
     ("The device beside the track, as a scene", "/wayside/")),
    ("Offer it an update you did not sign.",
     "Carry in a model or firmware image that your own team has not signed with the keys you hold, and try to load it.",
     "The unit refuses it. A unit accepts a new model only with your approval, signed with keys you keep. There is no vendor update path.",
     ("Who holds the signing keys", "/supply-chain/")),
]
TERM_FAQ["/acceptance-test/"] = ("Questions about the test", [
    ("Who runs the test, and when?", "Your own site team, on its own bench or at its own site. In a ninety day pilot it is the acceptance step of the field trial, in weeks 9 to 12, run on the pilot units before the decision at the end.", ("The ninety day pilot", "/pilot/")),
    ("Do we need anyone from Arab American Instruments present?", "No. Every check is something your team does with the unit and its own links, and every result is something your team sees for itself. An engineer can join if you ask.", ("Request a deployment", "/build/")),
    ("What if a check fails?", "Write it down on the sheet and send it to us with the unit's details. A unit that fails a check is not accepted, and the pilot plan is not closed until it passes.", ("The device security review", "/security-review/")),
])


def accept_link(text="Run the disconnected restart test yourself"):
    return f'<a href="{u("/acceptance-test/")}">{e(text)} <i>&rarr;</i></a>'


def ld_howto(path, name, desc, steps):
    return {"@context": "https://schema.org", "@type": "HowTo", "name": name, "description": desc, "url": SITE_URL + path,
            "step": [{"@type": "HowToStep", "position": i + 1, "name": t, "text": f"{d} You should see: {r}"} for i, (t, d, r, _) in enumerate(steps)]}


def accept_page():
    path = "/acceptance-test/"
    box = '<div class="pf"><span class="pfb">Pass</span><span class="pfb">Fail</span><span class="pfl">Date</span><span class="pfl">Tested by</span></div>'
    rows = "".join(
        f'<section class="psec"><div class="pnum mono">{i + 1:02d}</div><div class="pbody"><h2>{e(t)}</h2>'
        f'<h3>What you do</h3><p>{e(d)}</p><h3>What you should see</h3><p>{e(r)}</p>{box}'
        f'<p class="plink noprint"><a href="{u(l[1])}">{e(l[0])}</a></p></div></section>' for i, (t, d, r, l) in enumerate(ACCEPT))
    body = (
        f'<section class="phead"><div class="wrap">{label("Acceptance test")}<h1>The disconnected restart test for an edge AI device.</h1>'
        f'<p class="lede">Six checks your own team runs on its bench or at its site, before a device is accepted. Each one turns a statement on this site into a line you mark pass or fail yourself. In a ninety day pilot this is the acceptance step of the field trial, weeks 9 to 12.<br><br>Built inside your perimeter. Owned outright.</p>'
        f'<div class="actions"><a class="btn" href="{u(ACCEPT_PDF)}" download>Download the PDF</a><a class="btn ghost noprint" href="#" onclick="window.print();return false">Print the test sheet</a></div></div></section>'
        f'<article class="profile review accept paper"><div class="wrap">'
        f'<div class="pmast"><span>{MARK}</span><div><strong>Arab American Instruments</strong><br>{e(TAGLINE)}</div><div class="pdate mono">Acceptance test sheet. {profile_date()}</div></div>'
        f'<section class="psec"><div class="pnum mono">&nbsp;</div><div class="pbody"><h2>Before you start</h2>'
        f'<p>Note the device name and the unit on this sheet. Run the checks in order: checks two and three need every link still pulled from check one. Mark each check pass or fail, with the date and the name of the person who ran it.</p>'
        f'<div class="pf"><span class="pfl">Device</span><span class="pfl">Unit</span><span class="pfl">Site</span></div></div></section>'
        + rows
        + f'<section class="psec"><div class="pnum mono">&nbsp;</div><div class="pbody"><h2>Next</h2>'
        f'<p>The questions behind these checks are answered in words in <a href="{u("/security-review/")}">the device security review</a>, and the weeks around them are set out at <a href="{u("/pilot/")}">{SITE_URL}/pilot/</a>. To run the test on a pilot batch, send the outline of the site.</p>'
        f'<p class="pcontact"><a href="{u("/build/")}">{SITE_URL}/build/</a><br><a href="mailto:{CONTACT}">{CONTACT}</a></p></div></section>'
        f'<p class="pfoot mono">Arab American Instruments is a fully owned subsidiary of CodeNinja. {SITE_URL}/</p>'
        f'</div></article>'
        f'<section class="detail"><div class="wrap"><div class="actions"><a class="btn" href="{u("/build/") + PILOT_Q}">Request a pilot</a><a class="btn ghost" href="{u("/security-review/")}">Security review</a><a class="btn ghost" href="{u("/pilot/")}">The ninety day pilot</a></div></div></section>'
        + term_faq(path) + cta("Run it on your own bench.", "print-timelapse")
    )
    desc = "The disconnected restart test for an edge AI device: six checks your team runs, from pulling every uplink to refusing an unsigned update, each marked pass or fail."
    page(path, "The disconnected restart test for an edge AI device", desc, body, "/solutions/",
         ld=(ld_faq(path) or []) + [ld_howto(path, "The disconnected restart test for an edge AI device", desc, ACCEPT)])


# Move 8 (ep25 proposed, ep26 built, 15 Dec 2026): /inside-the-control-network/, the first drawn page. One inline SVG,
# drawn by cn_svg() from CN_BOXES and CN_ARROWS, shows where the devices sit between the field equipment, the link you
# own and Command on your servers, with what crosses each boundary written on the line. Every label is copy already on
# the site (LINK_NOTE, REVIEW, OWN). Revert: git revert the ep26 commit.
CN_BOXES = [
    ("Field equipment", ["Gates, yards, lines", "and vehicles"], False),
    ("The device", ["Site Camera, Solar Relay,", "Patrol Gateway.", "Models run on the unit."], False),
    ("The link you own", ["Mesh, radio or", "private network"], False),
    ("Command", ["On your own servers.", "Language models", "run here."], False),
    ("A public network", ["Reached only if you", "place one uplink"], True),
]
CN_ARROWS = [
    "Video and sensor data, read on the unit",
    "Events and short clips",
    "Reports to Command on your servers",
    "One uplink, only where you decide",
]
CN_BACK = "Updates carried in, checked and signed by you"
CN_ROWS = [
    ("What the device reads", "Video and sensor data from the gates, yards, lines and vehicles in front of it. Vision models read it on the unit at full frame rate, so the video stays on the unit.", ("The platform", "/platform/")),
    ("What crosses the link", "Events and short clips, over a mesh, a radio or a private network you own, to Command on your own servers. Updates travel the other way, carried in, checked and signed by your own team.", ("Air gapped operations", "/solutions/airgap/")),
    ("What never leaves", "The video, the models and the keys. There is no path to a public network unless you place one uplink, and no vendor update path you did not approve.", ("The device security review", "/security-review/")),
]
TERM_FAQ["/inside-the-control-network/"] = ("Questions about where the device sits", [
    ("Which side of the control network does the device sit on?",
     "Inside it. The device sits beside the field equipment it watches, reports over a link you own to Command on your own servers, and every part of that path is inside your perimeter.",
     ("The device security review", "/security-review/")),
    ("What if the site has no network at all?",
     "Each device keeps its records on the unit, and a Patrol Gateway or a Solar Relay carries events over a radio you own. Nothing is lost and nothing is sent elsewhere.",
     ("Which device fits a site with no link", "/hardware/choose/")),
    ("Who sees the video?",
     "Only you. The video is read on the unit and stays there. Events and short clips go only where you send them, to Command on your own servers.",
     ("Air gapped operations", "/solutions/airgap/")),
])


def _cn_text(x, y, lines, cls, anchor="middle", lh=17):
    return "".join(f'<text x="{x}" y="{y + i * lh}" class="{cls}" text-anchor="{anchor}">{e(t)}</text>' for i, t in enumerate(lines))


def _wrap(s, n):
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + [cur]


def cn_svg(tall=False):
    head = ('<marker id="cnh{t}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0 0L10 5L0 10z" class="cnhead"/></marker>').format(t="t" if tall else "w")
    mk = f'url(#cnh{"t" if tall else "w"})'
    s = []
    if not tall:
        W, bw, bh, y0 = 1200, 142, 150, 96
        gap = (W - 5 * bw) / 4
        xs = [i * (bw + gap) for i in range(5)]
        s.append(f'<rect x="-14" y="40" width="{xs[3] + bw + 28}" height="330" class="cnper"/>')
        s.append(f'<text x="0" y="66" class="cnlab">YOUR PERIMETER</text>')
        for i, (t, lines, outside) in enumerate(CN_BOXES):
            x = xs[i]
            s.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" class="cnbox{" out" if outside else ""}"/>')
            s.append(_cn_text(x + bw / 2, y0 + 40, [t], "cnt"))
            s.append(_cn_text(x + bw / 2, y0 + 70, _wrap(" ".join(lines), 19), "cns"))
        for i, a in enumerate(CN_ARROWS):
            x1, x2, y = xs[i] + bw + 6, xs[i + 1] - 6, y0 + bh / 2 + 22
            s.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" class="cnline{" dash" if i == 3 else ""}" marker-end="{mk}"/>')
            ls = _wrap(a, 13)
            s.append(_cn_text((x1 + x2) / 2, y - 12 - (len(ls) - 1) * 15, ls, "cna sm", lh=15))
        yb = y0 + bh + 50
        xa, xb = xs[3] + bw / 2, xs[1] + bw / 2
        s.append(f'<path d="M{xa} {y0 + bh + 6} V{yb} H{xb} V{y0 + bh + 6}" class="cnline back" marker-end="{mk}"/>')
        s.append(_cn_text((xa + xb) / 2, yb + 24, [CN_BACK], "cna"))
        vb = f"-20 20 {W + 40} 380"
    else:
        W, bw, bh, x0 = 340, 250, 112, 10
        gap = 104
        ys = [20 + i * (bh + gap) for i in range(5)]
        s.append(f'<rect x="0" y="6" width="{W}" height="{ys[3] + bh + 22}" class="cnper"/>')
        s.append(f'<text x="{W - 10}" y="{ys[3] + bh + 16}" class="cnlab" text-anchor="end">YOUR PERIMETER</text>')
        for i, (t, lines, outside) in enumerate(CN_BOXES):
            y = ys[i] + (14 if i == 4 else 0)
            s.append(f'<rect x="{x0}" y="{y}" width="{bw}" height="{bh}" class="cnbox{" out" if outside else ""}"/>')
            s.append(_cn_text(x0 + 16, y + 30, [t], "cnt", "start"))
            s.append(_cn_text(x0 + 16, y + 56, lines, "cns", "start"))
        for i, a in enumerate(CN_ARROWS):
            y1, y2 = ys[i] + bh + 6, ys[i + 1] - 6 + (14 if i == 3 else 0)
            s.append(f'<line x1="44" y1="{y1}" x2="44" y2="{y2}" class="cnline{" dash" if i == 3 else ""}" marker-end="{mk}"/>')
            ls = _wrap(a, 24)
            s.append(_cn_text(60, (y1 + y2) / 2 - (len(ls) - 1) * 8 + 5, ls, "cna", "start", lh=16))
        xr = x0 + bw + 40
        s.append(f'<path d="M{x0 + bw + 6} {ys[3] + bh / 2} H{xr} V{ys[1] + bh / 2} H{x0 + bw + 8}" class="cnline back" marker-end="{mk}"/>')
        cy = (ys[1] + ys[3] + bh) / 2
        s.append(f'<text x="{xr + 16}" y="{cy}" class="cna" text-anchor="middle" transform="rotate(-90 {xr + 16} {cy})">{e(CN_BACK)}</text>')
        vb = f"0 0 {W + 30} {ys[4] + bh + 30}"
    cls = "cn tall" if tall else "cn wide"
    return (f'<svg class="{cls}" viewBox="{vb}" role="img" aria-labelledby="cnt{cls[-4:]}" preserveAspectRatio="xMidYMin meet">'
            f'<title id="cnt{cls[-4:]}">Where an edge AI device sits inside the control network</title><defs>{head}</defs>' + "".join(s) + "</svg>")


def cn_link(text="See where the device sits, drawn"):
    return f'<a href="{u("/inside-the-control-network/")}">{e(text)} <i>&rarr;</i></a>'


def control_network_page():
    path = "/inside-the-control-network/"
    words = "".join(f"<li><b>{e(t)}</b>: {e(' '.join(l))}</li>" for t, l, _ in CN_BOXES)
    cross = "".join(f"<li>{e(a)}.</li>" for a in CN_ARROWS + [CN_BACK])
    rows = "".join(
        f'<section class="psec"><div class="pnum mono">{i + 1:02d}</div><div class="pbody"><h2>{e(t)}</h2><p>{e(a)}</p>'
        f'<p class="plink"><a href="{u(l[1])}">{e(l[0])}</a></p></div></section>' for i, (t, a, l) in enumerate(CN_ROWS))
    body = (
        f'<section class="phead"><div class="wrap">{label("Inside the control network")}<h1>Where an edge AI device sits inside the control network.</h1>'
        f'<p class="lede">One drawing for the security team: the field equipment, the device beside it, the link you own and Command on your own servers, with what crosses each boundary written on the line.<br><br>Built inside your perimeter. Owned outright.</p>'
        f'<div class="actions"><a class="btn" href="{u("/security-review/")}">Read the security review</a><a class="btn ghost" href="{u("/build/")}">Request a deployment</a></div></div></section>'
        f'<section class="paper cnfig"><div class="wrap"><figure>{cn_svg()}{cn_svg(True)}'
        f'<figcaption class="mono">Read from the field equipment outward. The dashed line is the perimeter you own.</figcaption></figure>'
        f'<div class="cnwords"><div>{label("The drawing in words")}<ol>{words}</ol></div><div>{label("What crosses each line")}<ul>{cross}</ul></div></div></div></section>'
        f'<article class="profile paper"><div class="wrap">' + rows
        + f'<section class="psec"><div class="pnum mono">&nbsp;</div><div class="pbody"><h2>Next</h2>'
        f'<p>The ten questions a security team asks before a device may enter a site are answered in <a href="{u("/security-review/")}">the device security review</a>. '
        f'One site told as a scene, a freight train passing a wayside unit, is on <a href="{u("/wayside/")}">the rail wayside page</a>. An airport laid out by network segment, curb to perimeter, is on <a href="{u("/airports/")}">the airports page</a>. '
        f'The software side, for critical infrastructure operators, is the critical infrastructure cybersecurity page on <a href="{REVIEW_SISTER}">codeatoms.ai</a>.</p></div></section>'
        f'</div></article>'
        + term_faq(path)
        + cta("Draw your own site with us.", "print-timelapse")
    )
    page(path, "Where an edge AI device sits inside the control network", "One drawing of where an edge AI device sits inside the control network: field equipment, the device, the link you own and Command on your servers, and what crosses each line.", body, "/solutions/", ld=ld_faq(path))


# Move 9 (ep26 proposed, ep27 built, 16 Dec 2026): /deploy-with-us/, the first AAI page written for the firm that deploys
# for a client: integrators and consulting firms. Who brings what, who holds what at handover, and a prefilled request.
# Revert: git revert the ep27 commit.
PARTNER_Q = "?kind=partner"
PARTNER_SISTER = "https://codeatoms.ai/partners/"
PARTNER = [
    ("What the partner brings", [
        "The client, and the relationship with them.",
        "The site survey: where devices go, what links exist, what may never leave.",
        "Installation on the client's vehicles, crews and sites.",
        "First line support, in the client's language and time zone.",
    ]),
    ("What Arab American Instruments brings", [
        "The devices by name: Fleet Vision Unit, Vehicle Interface Module, Field Band, Guide Hub, Patrol Gateway, Solar Relay, Charging Dock and Site Camera.",
        "Vision and language models running on the unit, open weights, self hosted.",
        "Command on the client's own servers.",
        "The ninety day pilot, run with the partner from requirement to handover.",
    ]),
    ("What the client holds at handover", [
        "The devices, and the design files.",
        "The bill of materials, with the maker and origin of every part.",
        "The firmware source and the signing keys.",
        "The choice of where to build the next thousand units.",
    ]),
]
PARTNER_STEPS = [
    ("You bring the requirement", "The partner writes down with the client what must be sensed, sent or controlled, where, and what may never leave the site."),
    ("We run the pilot with you", "A batch of 10 to 100 units is built, installed by the partner and measured in the field against targets set together."),
    ("The client owns the result", "At week 12 the client holds the design, the parts list and the keys, and the partner keeps the relationship."),
]
TERM_FAQ["/deploy-with-us/"] = ("Questions from deployment partners", [
    ("Who does the client contract with?", "The client chooses. A partner can hold the contract and bring us in for the devices and the pilot, or the client can contract with each of us directly. Either way the deployment is scoped to the site it will run on.", ("Request a partner deployment", "/build/" + PARTNER_Q)),
    ("Who supports the devices after handover?", "The partner gives first line support on site. Our engineers stand behind the devices, the models on the unit and Command, and the client holds the firmware source and the keys if it ever wants to support them itself.", ("What the client owns", "/supply-chain/")),
    ("Can the partner bring its own models?", "Yes. The devices run open weights hosted by the client, so a partner can bring the models it already trusts and run them on the unit inside the client's perimeter.", ("The device security review", "/security-review/")),
])


def partner_link(text="Deploy with us: for integrators and consulting firms"):
    return f'<a href="{u("/deploy-with-us/")}">{e(text)} <i>&rarr;</i></a>'


def partner_page():
    path = "/deploy-with-us/"
    actions = f'<div class="actions">{pill(u("/build/") + PARTNER_Q, "Request a partner deployment", True)}{pill(u("/pilot/"), "See the ninety day pilot")}</div>'
    head = film_head("engineer-scope", "Deployments · For integrators and consulting firms", "Edge AI deployment partners for integrators and consulting firms.", "You keep the client. We bring the devices.", "For the firm that will install the device and stand in front of the client: what each side brings, and who holds what when the work is done.<br><br>Built inside your perimeter. Owned outright.", actions)
    cols = "".join(f'<div><span class="mono n">0{i + 1}</span><h3>{e(t)}</h3><ul class="points">{"".join(f"<li>{e(x)}</li>" for x in xs)}</ul></div>' for i, (t, xs) in enumerate(PARTNER))
    three = f'<section class="own"><div class="wrap">{label("Who brings what")}<div class="own4 own3">{cols}</div></div></section>'
    st = "".join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in PARTNER_STEPS)
    steps = (f'<section class="steps"><div class="wrap">{label("Three steps")}<ol>{st}</ol>'
             f'<p class="plink">{pilot_link("See the ninety day pilot the partner runs with us, week by week")}</p></div></section>')
    sister = (f'<section class="detail"><div class="wrap"><p class="lede">The software side, for the same firms, is the consulting partners page on <a href="{PARTNER_SISTER}">codeatoms.ai</a>. The devices behind each of its US designs are on <a href="{u("/designs/")}">one page</a>, and every device is one row in <a href="{u("/hardware/register/")}">the device register</a>, free to download. '
              f'Before a device enters a client site, its security team can read <a href="{u("/security-review/")}">the device security review</a> and <a href="{u("/inside-the-control-network/")}">one drawing of where the device sits</a>, and run <a href="{u("/acceptance-test/")}">the disconnected restart test</a> on the pilot units.</p>'
              f'<div class="actions"><a class="btn" href="{u("/build/") + PARTNER_Q}">Request a partner deployment</a><a class="btn ghost" href="{u("/profile/")}">Company profile</a></div></div></section>')
    body = head + three + steps + sister + term_faq(path) + cta("Bring us the requirement. Keep the client.", "print-timelapse")
    page(path, "Edge AI deployment partners for integrators and consulting firms", "For integrators and consulting firms that deploy edge AI devices for a client: what the partner brings, what we bring, and what the client holds at handover.", body, "/about/", ld=ld_faq(path))


# Move 10 (ep27 proposed, ep28 built, 17 Dec 2026): /wayside/, the first AAI page told as one field scene and the first
# rail surface: a freight train passing a wayside site, in order of events, with the CodeNinja Atoms film on the same
# problem (loaded from YouTube only on a click) and the sister design on codeatoms.ai. The bearing reading comes from the
# railroad's own detector; our devices read, flag and report. Revert: git revert the ep28 commit.
WAYSIDE_Q = "?industry=rail"
WAYSIDE_YT = "QkEzS2pEOdU"
WAYSIDE_SISTER = "https://codeatoms.ai/wayside-bearing-watch-us/"
WAYSIDE = [
    ("As it passes", "The train passes.", "A freight train passes a wayside site, far from the nearest town. The railroad's own detector reads each bearing as it goes by, as it does today.", "Nothing about the train or the detector changes."),
    ("On the unit", "The unit reads each axle.", "A Site Camera on the pole watches the train, and the unit beside the track takes each bearing reading from the detector. Both are read on the unit, where they are captured.", "The video and the readings stay on the unit."),
    ("On the unit", "The model flags a bearing running hot.", "The model on the unit sets this reading beside the trend Command holds for the same car. A bearing that warms from one site to the next is flagged early, before it reaches an alarm.", "The model is open weights, hosted by you, and US origin on request."),
    ("Over your radio", "The event crosses a link you own.", "The event and a short clip go pole to pole over Solar Relays, or through a Patrol Gateway on a maintenance vehicle, to Command on the railroad's own servers.", "No public carrier, unless you place one uplink."),
    ("At the yard", "The crew sets out the car.", "The yard sees the car, the axle and the trend, and the crew decides. The device changes nothing in dispatch or signalling. It reports, and people act.", "Switch the device off and trains run as before."),
]
TERM_FAQ["/wayside/"] = ("Questions from railroads", [
    ("What if the radio is down?", "The unit carries its own model and keeps deciding. It stores what it sees on the unit and forwards the event when a link you own returns. Nothing is lost and nothing is sent elsewhere.", ("Coverage off the network", "/solutions/coverage/")),
    ("Whose models run on the unit?", "Open weight models that the railroad hosts. For buyers whose rules require it, every model on every device is a US origin open weight model, hosted on your own servers in the United States.", ("Edge AI devices in the United States", "/united-states/")),
    ("What happens if the device is switched off?", "Trains run as before. The device watches and reports beside the track, and the railroad's own detectors, dispatch and signalling keep working without it.", ("Where the device sits, drawn", "/inside-the-control-network/")),
])


def wayside_link(text="Edge AI at the wayside for US freight railroads"):
    return f'<a href="{u("/wayside/")}">{e(text)} <i>&rarr;</i></a>'


def wayside_page():
    path = "/wayside/"
    actions = f'<div class="actions">{pill(u("/build/") + WAYSIDE_Q, "Request a deployment", True)}{pill("#film", "Watch the film")}</div>'
    head = film_head("rail-crossing", "Deployments · Rail wayside · United States", "Edge AI at the wayside for US freight railroads.", "One scene, from a passing train to the yard.", "What sits beside the track, what it reads, and what reaches the yard, told in the order it happens. Written from Dallas for Texas and US railroads.<br><br>Built inside your perimeter. Owned outright.", actions)
    rows = "".join(f'<li><div class="pw mono">{i + 1:02d} · {e(w)}</div><div class="pd"><h3>{e(t)}</h3><p>{e(a)}</p></div><div class="ps"><span class="mono">What stays yours</span><p>{e(b)}</p></div></li>' for i, (w, t, a, b) in enumerate(WAYSIDE))
    scene = (f'<section class="pilot paper"><div class="wrap">{label("The scene")}<h2>Five moments. One car set out in time.</h2>'
             f'<ol class="ptime">{rows}</ol>'
             f'<div class="actions"><a class="btn" href="{u("/build/") + WAYSIDE_Q}">Request a deployment</a><a class="btn ghost" href="{u("/pilot/")}">The ninety day pilot</a><a class="btn ghost" href="{u("/security-review/")}">Security review</a></div><p class="plink">{accept_link("Test the wayside unit yourself: the disconnected restart test")}</p></div></section>')
    devs = "".join(product_card(PBY[d]) for d in ("site-camera", "solar-relay", "patrol-gateway"))
    hw = f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>The devices beside the track.</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid3">{devs}</div></div></section>'
    film = (f'<section class="wvid" id="film"><div class="wrap">{label("The software side, on film")}<h2>Catch an overheating bearing two detectors early.</h2>'
            f'<button class="ytload" type="button" data-yt="{WAYSIDE_YT}" aria-label="Play the film"><img src="{u("/assets/video/radio-site.jpg")}" alt="An engineer on a radio at a field site" loading="lazy"><span class="play"></span></button>'
            f'<p class="plink">A CodeNinja Atoms film, four minutes. It loads from YouTube only when you press play. '
            f'The design behind it, wayside bearing watch for a freight railroad, is on <a href="{WAYSIDE_SISTER}">codeatoms.ai</a>.</p></div></section>')
    script = ("<script>(function(){var b=document.querySelector('.ytload');if(!b)return;b.addEventListener('click',function(){var f=document.createElement('iframe');"
              "f.src='https://www.youtube-nocookie.com/embed/'+b.getAttribute('data-yt')+'?autoplay=1&rel=0';f.title='Catch an overheating bearing two detectors early';"
              "f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;var d=document.createElement('div');d.className='ytload on';d.appendChild(f);b.parentNode.replaceChild(d,b);"
              "if(window.gtag)gtag('event','wayside_video_play');});})();</script>")
    body = head + scene + film + hw + own_strip() + term_faq(path) + cta("Start with one wayside site.", "print-timelapse")
    page(path, "Edge AI at the wayside for US freight railroads", "Edge AI at the wayside for US freight railroads: one trackside scene from a passing train to the yard, on devices and models the railroad owns.", body + script, "/solutions/", ld=ld_faq(path))


# Move 12 (ep29 proposed, ep30 built, 19 Dec 2026): /underground/, the first mining surface and the first page laid out
# along a physical route, portal to working face, with one cross section drawn by ug_svg(). Every claim is already on the
# site (LINK_NOTE none, REVIEW, OWN); public device names only. Revert: git revert the ep30 commit.
UNDERGROUND_Q = "?industry=mining"
UNDERGROUND = [
    ("At the portal", "Portal and charging", "Charging Dock, Patrol Gateway",
     "Field Bands and Guide Hubs dock here at the end of a shift. The Patrol Gateway at the portal is where events from below ground meet the link you own to Command on your own servers.",
     "Records come off the unit only into Command, inside your perimeter."),
    ("Along the drift", "The haulage way", "Patrol Gateway",
     "A Patrol Gateway rides a haulage vehicle. It collects events from the stations it passes and carries them out toward the portal, hop by hop, over a radio the mine owns.",
     "No public carrier below ground, and none above unless you place one uplink."),
    ("At the section", "The section and its machines", "Site Camera",
     "A Site Camera watches the section where the machines work. The vision model reads the video on the unit, where it is captured, and keeps working with every link down.",
     "The video stays on the unit. Only events and short clips move."),
    ("At the face", "The working face", "Field Band",
     "Each crew member at the face wears a Field Band. It keeps its records on the unit and hands them on when the crew passes a gateway on the way out.",
     "Nothing is lost when there is no signal, and nothing is sent elsewhere."),
]
TERM_FAQ["/underground/"] = ("Questions from mine operators", [
    ("What if there is no signal below ground?",
     "Each device keeps its records on the unit and keeps deciding with the model it carries. A Patrol Gateway carries events toward the portal over a radio the mine owns. Nothing is lost and nothing is sent elsewhere.",
     ("Air gapped operations", "/solutions/airgap/")),
    ("Whose models run on the units?",
     "Open weight models that the mine hosts on its own servers. For buyers whose rules require it, every model on every device is a US origin open weight model.",
     ("Edge AI devices in the United States", "/united-states/")),
    ("What happens if a unit is switched off?",
     "The mine runs as before. The devices watch and report, and nothing in the machines or the mine's own systems depends on them.",
     ("Run the disconnected restart test", "/acceptance-test/")),
])


def ug_svg(tall=False):
    t = "t" if tall else "w"
    head = (f'<marker id="ugh{t}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0 0L10 5L0 10z" class="cnhead"/></marker>')
    mk = f"url(#ugh{t})"
    s = []
    if not tall:
        W = 1200
        c = lambda x: 150 + (x - 80) * 0.2
        s.append('<line x1="-10" y1="40" x2="1210" y2="40" class="cnline"/>')
        s.append('<text x="1200" y="30" class="cnlab" text-anchor="end">SURFACE</text>')
        s.append(f'<path d="M105 40 V{c(105) - 25} L1160 {c(1160) - 25}" class="cnper"/>')
        s.append(f'<path d="M55 40 V{c(55) + 25} L1160 {c(1160) + 25}" class="cnper"/>')
        xs = [170, 480, 790, 1090]
        for i, x in enumerate(xs):
            st, y = UNDERGROUND[i], c(xs[i])
            s.append(f'<circle cx="{x}" cy="{y}" r="9" class="cnbox"/>')
            s.append(_cn_text(x, y + 4, [str(i + 1)], "cnlab"))
            s.append(_cn_text(x, y - 80, [st[1]], "cnt"))
            s.append(_cn_text(x, y - 58, _wrap(st[2], 24), "cns"))
        for i in range(3):
            x1, x2 = xs[i + 1] - 30, xs[i] + 30
            s.append(f'<line x1="{x1}" y1="{c(x1) + 50}" x2="{x2}" y2="{c(x2) + 50}" class="cnline back" marker-end="{mk}"/>')
            mx = (x1 + x2) / 2
            s.append(_cn_text(mx, c(mx) + 84, _wrap("Events, hop by hop, over a radio the mine owns", 26), "cna sm", lh=15))
        s.append(f'<line x1="80" y1="{c(80)}" x2="80" y2="6" class="cnline dash" marker-end="{mk}"/>')
        s.append(_cn_text(94, 22, ["To Command on your own servers"], "cna", "start"))
        s.append(f'<text x="1200" y="{c(1160) + 100}" class="cnlab" text-anchor="end">THE DRIFT, PORTAL TO FACE</text>')
        vb = f"-20 0 {W + 40} 480"
    else:
        W = 340
        ys = [70, 250, 430, 610]
        s.append('<line x1="0" y1="30" x2="340" y2="30" class="cnline"/>')
        s.append('<text x="0" y="20" class="cnlab">SURFACE</text>')
        s.append('<path d="M20 30 V700 M68 30 V700" class="cnper"/>')
        for i, y in enumerate(ys):
            st = UNDERGROUND[i]
            s.append(f'<circle cx="44" cy="{y}" r="9" class="cnbox"/>')
            s.append(_cn_text(44, y + 5, [str(i + 1)], "cnlab"))
            s.append(_cn_text(88, y, [st[1]], "cnt", "start"))
            s.append(_cn_text(88, y + 24, _wrap(st[2], 26), "cns", "start"))
        for i in range(3):
            y1, y2 = ys[i + 1] - 20, ys[i] + 60
            s.append(f'<line x1="44" y1="{y1}" x2="44" y2="{y2}" class="cnline back" marker-end="{mk}"/>')
            s.append(_cn_text(88, (y1 + y2) / 2 - 4, _wrap("Events move out, hop by hop, over a radio the mine owns", 28), "cna", "start", lh=16))
        s.append(f'<text x="330" y="720" class="cnlab" text-anchor="end">PORTAL AT TOP, FACE BELOW</text>')
        vb = f"-10 0 {W + 20} 740"
    cls = "cn tall" if tall else "cn wide"
    return (f'<svg class="{cls}" viewBox="{vb}" role="img" aria-labelledby="ugt{t}" preserveAspectRatio="xMidYMin meet">'
            f'<title id="ugt{t}">A cross section of an underground mine from the portal to the working face, with the device at each station</title><defs>{head}</defs>' + "".join(s) + "</svg>")


def underground_link(text="Edge AI for US underground mines"):
    return f'<a href="{u("/underground/")}">{e(text)} <i>&rarr;</i></a>'


def underground_page():
    path = "/underground/"
    actions = f'<div class="actions">{pill(u("/build/") + UNDERGROUND_Q, "Request a deployment", True)}{pill("#route", "Walk the route")}</div>'
    head = film_head("radio-site", "Deployments · Underground mining · United States", "Edge AI for US underground mines.", "Walked from the portal to the working face.", "Where each unit sits, what it reads on the unit, and how an event gets out of a mine with no signal, told station by station. Written from Dallas for US mine operators.<br><br>Built inside your perimeter. Owned outright.", actions)
    rows = "".join(f'<li><div class="pw mono">{i + 1:02d} · {e(w)}</div><div class="pd"><h3>{e(t)}</h3><p><b>{e(d)}.</b> {e(a)}</p></div><div class="ps"><span class="mono">What stays yours</span><p>{e(b)}</p></div></li>' for i, (w, t, d, a, b) in enumerate(UNDERGROUND))
    route = (f'<section class="pilot paper" id="route"><div class="wrap">{label("The route")}<h2>Four stations. One way out.</h2>'
             f'<ol class="ptime">{rows}</ol></div></section>')
    fig = (f'<section class="paper cnfig"><div class="wrap">{label("The cross section")}<figure>{ug_svg()}{ug_svg(True)}'
           f'<figcaption class="mono">Read from the portal down. Events travel back up the drift toward the portal; the video never does.</figcaption></figure>'
           f'<div class="actions"><a class="btn" href="{u("/build/") + UNDERGROUND_Q}">Request a deployment</a><a class="btn ghost" href="{u("/pilot/")}">The ninety day pilot</a><a class="btn ghost" href="{u("/security-review/")}">Security review</a></div>'
           f'<p class="plink">{accept_link("Test each unit yourself: the disconnected restart test")}</p></div></section>')
    devs = "".join(product_card(PBY[d]) for d in ("charging-dock", "patrol-gateway", "site-camera", "field-band"))
    hw = f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>The devices along the drift.</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid4 devs">{devs}</div></div></section>'
    body = head + route + fig + hw + own_strip() + term_faq(path) + cta("Start with one section of one mine.", "print-timelapse")
    page(path, "Edge AI for US underground mines", "Edge AI for US underground mines: four stations from the portal to the working face, on devices and models the mine owns, with no signal needed below ground.", body, "/solutions/", ld=ld_faq(path))


# Move 15 (ep32 proposed, ep33 built, 22 Dec 2026): /airports/, the first airport page and the first laid out by network
# segment: four zones from the landside curb to the airfield perimeter, the device in each, the segment it reports into
# and what keeps running when that segment is cut off. No airport, airline, operator, person or figure named; no
# regulator named. Revert: git revert the ep33 commit.
AIRPORT_Q = "?industry=airports"
AIRPORT = [
    ("Landside", "Curb, roads and parking", "Site Camera",
     "Site Cameras watch the curb, the access roads and the parking structures. The vision model reads the video on the unit and sends an event when a lane blocks or a vehicle stays where it should not.",
     "Reports into the landside IT segment.", "Each camera keeps reading and keeps its records on the unit until the link returns."),
    ("Terminal", "Service areas and the baggage hall", "Site Camera, Field Band",
     "Site Cameras cover the service corridors and the baggage hall. Ramp and baggage crews wear a Field Band that records where each crew member is and raises an alert on a fall or a missed check in.",
     "Reports into the terminal OT segment, beside the baggage handling controls.", "The bands and cameras keep recording; nothing in the baggage system depends on them."),
    ("Ramp", "Apron vehicles", "Fleet Vision Unit, Vehicle Interface Module",
     "Tugs and service trucks carry a Fleet Vision Unit for the road and cab and a Vehicle Interface Module that reads the vehicle's own data. Events cover speed near aircraft, near misses and idle time.",
     "Reports into the ramp OT segment over a radio the airport owns.", "Each vehicle keeps its events and hands them on when it is back in range."),
    ("Airfield", "The perimeter", "Solar Relay, Patrol Gateway",
     "Solar Relays carry the mesh along the perimeter fence where there is no power. A Patrol Gateway on the patrol vehicle collects events from the relays and the cameras it passes and shows them on a map in the cab.",
     "Reports into the airfield OT segment, apart from the airfield lighting controls.", "The relays run on their own power and the gateway keeps the map live inside the vehicle."),
]
TERM_FAQ["/airports/"] = ("Questions from airport technology and security leads", [
    ("Which network segment does each device sit on?",
     "The one that already serves its zone: landside cameras on the IT segment, terminal and baggage units on the terminal OT segment, apron vehicles on the ramp segment and the perimeter on the airfield segment. Nothing needs a new path between segments.",
     ("Where the device sits, drawn", "/inside-the-control-network/")),
    ("How do events cross from OT to IT?",
     "One way only, over a link the airport owns, into Command on the airport's own servers. Nothing on the IT side can reach back into a device on the OT side.",
     ("The device security review", "/security-review/")),
    ("What keeps running if OT is cut off from IT?",
     "Everything in the field. Each device keeps reading with the model it carries and keeps its records on the unit, and the airport's own systems run as before because nothing in them depends on these devices.",
     ("Run the disconnected restart test", "/acceptance-test/")),
])


def airports_link(text="Edge AI devices for US airports"):
    return f'<a href="{u("/airports/")}">{e(text)} <i>&rarr;</i></a>'


def airports_page():
    path = "/airports/"
    actions = f'<div class="actions">{pill(u("/build/") + AIRPORT_Q, "Request a deployment", True)}{pill("#zones", "Walk the zones")}</div>'
    head = film_head("cams-sunset", "Deployments · Airports · Dallas and the United States", "Edge AI devices for US airports.", "From the landside curb to the airfield perimeter.", "Where each unit sits, which network segment it reports into, and what keeps running when OT is cut off from IT. Written from our Dallas headquarters for the airport technology and security lead.<br><br>Built inside your perimeter. Owned outright.", actions)
    rows = "".join(f'<li><div class="pw mono">{i + 1:02d} · {e(w)}</div><div class="pd"><h3>{e(t)}</h3><p><b>{e(d)}.</b> {e(a)}</p></div><div class="ps"><span class="mono">Segment</span><p>{e(sg)}</p><span class="mono">When the segment is cut off</span><p>{e(k)}</p></div></li>' for i, (w, t, d, a, sg, k) in enumerate(AIRPORT))
    zones = (f'<section class="pilot paper" id="zones"><div class="wrap">{label("The zones")}<h2>Four zones. Four segments.</h2>'
             f'<ol class="ptime">{rows}</ol></div></section>')
    seg = (f'<section class="detail"><div class="wrap"><div class="cols"><div>{label("The segments")}<h2>Events cross from OT to IT one way.</h2>'
           f'<p>Each device reports into the segment that already serves its zone. Events leave the OT side one way only, over a link the airport owns, into Command on the airport\'s own servers.</p>'
           f'<p>Nothing on the IT side can reach back into a device. The video stays on the unit; only events and the short clips you choose move.</p></div>'
           f'<aside>{label("Read next")}{pill(u("/inside-the-control-network/"), "Where the device sits, drawn")}{pill(u("/security-review/"), "The device security review")}{pill(u("/acceptance-test/"), "The disconnected restart test")}{pill(u("/united-states/"), "Edge AI devices in the United States")}</aside></div></div></section>')
    devs = "".join(product_card(PBY[d]) for d in ("site-camera", "field-band", "fleet-vision-unit", "patrol-gateway"))
    hw = f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>The devices across the airport.</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid4 devs">{devs}</div></div></section>'
    body = head + zones + seg + hw + own_strip() + term_faq(path) + cta("Start with one zone of one airport.", "print-timelapse")
    page(path, "Edge AI devices for US airports", "Edge AI devices for US airports: four zones from the landside curb to the airfield perimeter, the network segment each reports into, and what runs when OT is cut off.", body, "/solutions/", ld=ld_faq(path))


# Move 13 (ep30 proposed, ep31 built, 20 Dec 2026): /one-event/, the first specimen page. One gate event as a Site Camera
# sends it, field by field, with who holds each field and what is never in the record. Values are illustrative; no
# terminal, operator, port or person is named. Revert: git revert the ep31 commit.
EVENT_Q = "?industry=ports"
EVENT = [
    ("when", "20 Dec 2026, 06:42:10 UTC", "The moment the model decided", "You"),
    ("where", "Gate 3, inbound lane", "The place, in your own names", "You"),
    ("device", "Site Camera, unit 07", "Which unit saw it", "You"),
    ("saw", "A truck with one container stopped at the gate", "What the model saw, in plain words", "You"),
    ("model", "Open weight vision model, version 4", "Which model decided, and which version", "You, on your own servers"),
    ("clip", "A twelve second clip, kept on Command", "A reference to the short clip, never the clip itself", "You"),
    ("sent to", "Command, on your own servers", "The only place the record goes", "You"),
]
EVENT_NEVER = [
    "The video. It stays on the unit and leaves only as the short clips you choose.",
    "The keys. You hold them, so only you can update a model or the firmware.",
    "Anything sent to a public network, unless you place one uplink yourself.",
]
TERM_FAQ["/one-event/"] = ("Questions from terminal and security engineers", [
    ("Can we read the raw record?",
     "Yes. Every event lands on Command on your own servers as a plain record, field by field, the same as this page. You can read it, export it and keep it as long as your own rules say.",
     ("Where the device sits, drawn", "/inside-the-control-network/")),
    ("What happens to the history if we change the model?",
     "Nothing is lost. The model and its version are a field on every event, so the records from the earlier model stay as they were and the new model writes its own from the day you swap it.",
     ("The device security review", "/security-review/")),
    ("Where is the video?",
     "On the unit that captured it. The record carries a reference to a short clip, and the clip goes only where you send it. The full video never leaves the device.",
     ("Run the disconnected restart test", "/acceptance-test/")),
])

# ep31 search fix (pick, position 5.7): a questions block in searcher words on the Patrol Gateway page, from claims the
# page already makes. Revert: delete TERM_FAQ["/hardware/patrol-gateway/"] (device pages render no block without it).
# ep33 search fix (Search Console: "vehicle gateway module" 15 impressions at 50.9, "pilot vehicle interface" 24.7,
# "vehicle control interface" 56.0): a questions block in those words on the Vehicle Interface Module page, from claims
# the page already makes. Revert: delete TERM_FAQ["/hardware/vehicle-interface-module/"].
TERM_FAQ["/hardware/vehicle-interface-module/"] = ("Questions about the Vehicle Interface Module", [
    ("What is a vehicle gateway module?",
     "A small unit that plugs into the vehicle's own diagnostic or fleet management port, reads the vehicle's data and passes it on. The Vehicle Interface Module reads speed, fuel, faults, hours and load, and powers the camera unit beside it.",
     ("Fleet Vision Unit", "/hardware/fleet-vision-unit/")),
    ("Which vehicles does it work with?",
     "Light and medium trucks through the standard diagnostic port, and heavy trucks through the fleet management port. Where a vehicle gives no speed or distance, GPS does.",
     ("Request a deployment", "/build/?platform=vehicle-interface-module")),
    ("Can we pilot it on part of a fleet first?",
     "Yes. A pilot starts with a few vehicles, and the module needs no change to the vehicle's own systems. Each unit keeps its records when the link is down and sends them when it returns.",
     ("The ninety day pilot", "/pilot/")),
])

TERM_FAQ["/hardware/patrol-gateway/"] = ("Questions about the Patrol Gateway", [
    ("What is a vehicle mesh gateway?",
     "A roof unit on a patrol or safety vehicle that picks up the mesh where it ends. It carries events from bands, relays and cameras over long range radio, and over cellular or satellite links where they exist, and shows each one on a live map in the cab.",
     ("Air gapped links", "/products/network/")),
    ("How does search mode find a missing wearer?",
     "In search mode a missing Field Band reports every few seconds. The display in the cab shows the signal strengthening as the vehicle closes in, so the crew drives toward the wearer instead of searching blind.",
     ("Field Band", "/hardware/field-band/")),
    ("Does it work beyond cellular cover?",
     "Yes. The gateway reaches much further than a backpack unit, and it keeps working on the mesh and the links you own when there is no cellular cover at all.",
     ("Air gapped operations", "/solutions/airgap/")),
])


def one_event_link(text="One gate event, field by field"):
    return f'<a href="{u("/one-event/")}">{e(text)} <i>&rarr;</i></a>'


def one_event_page():
    path = "/one-event/"
    actions = f'<div class="actions">{pill(u("/build/") + EVENT_Q, "Request a deployment", True)}{pill("#record", "Read the record")}</div>'
    head = film_head("harbor-night", "Deployments · Ports and terminals · United States", "What an edge AI camera sends.", "One event, field by field.", "A container truck arrives at a terminal gate. A Site Camera sees it, decides on the unit, and sends one record. This is that record, every field, who holds it, and what is never in it.<br><br>Built inside your perimeter. Owned outright.", actions)
    w = max(len(k) for k, *_ in EVENT)
    rec = "\n".join(f"{k.ljust(w)}  {v}" for k, v, *_ in EVENT)
    rows = "".join(f'<tr><td data-l="Field"><b class="mono">{e(k)}</b></td><td data-l="Example">{e(v)}</td><td data-l="What it is for">{e(f)}</td><td data-l="Who holds it">{e(h)}</td></tr>' for k, v, f, h in EVENT)
    never = "".join(f"<li>{e(n)}</li>" for n in EVENT_NEVER)
    spec = (f'<section class="paper evspec" id="record"><div class="wrap">{label("The record")}<h2>One gate event, as it leaves the camera.</h2>'
            f'<div class="evcols"><figure class="evrec"><figcaption class="mono">Event record · illustrative values</figcaption><pre>{e(rec)}</pre></figure>'
            f'<div class="tw evtw"><table class="data evt"><thead><tr><th>Field</th><th>Example</th><th>What it is for</th><th>Who holds it</th></tr></thead><tbody>{rows}</tbody></table></div></div>'
            f'<div class="evnever">{label("Never in the record")}<ul class="points">{never}</ul></div>'
            f'<p class="fine">The values on this page are illustrative. The fields are the ones every event carries.</p></div></section>')
    memory = (f'<section class="detail"><div class="wrap"><div class="cols"><div>{label("Memory over model")}<h2>Swap the model. Keep every record.</h2>'
              f'<p>The model and its version are a field on every event. When you move to a newer open weight model, every record the earlier one wrote stays exactly as it was, and you can still tell which model saw what.</p>'
              f'<p>The history of every shift at the gate belongs to you, not to the model that happened to be running.</p></div>'
              f'<aside>{label("Read next")}<p class="plink">{accept_link("The disconnected restart test")}</p><p class="plink"><a href="{u("/security-review/")}">The device security review <i>&rarr;</i></a></p><p class="plink"><a href="{u("/inside-the-control-network/")}">Where the device sits, drawn <i>&rarr;</i></a></p></aside></div></div></section>')
    devs = "".join(product_card(PBY[d]) for d in ("site-camera", "fleet-vision-unit", "patrol-gateway"))
    hw = f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>The devices at the gate.</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid3">{devs}</div></div></section>'
    body = head + spec + memory + hw + own_strip() + term_faq(path) + cta("Start with one gate.", "print-timelapse")
    page(path, "What an edge AI camera sends: one event, field by field", "What an edge AI camera sends: one gate event field by field, who holds each field, and what never leaves the unit, on devices and models you own.", body, "/solutions/", ld=ld_faq(path))


# Move 14 (ep31 proposed, ep32 built, 21 Dec 2026): /tender-questions/, the first page a buyer copies into their own
# document. Twelve vendor neutral questions a utility (or any site owner) can paste into a tender for edge AI devices,
# each with what a good answer looks like and where AAI answers it, a Copy all button and a plain text file with the
# questions only. No utility, person, competitor or figure named. Revert: git revert the ep32 commit.
TENDER_Q = "?industry=utilities"
TENDER = [
    ("Ownership", "Who holds the signing keys for firmware and model updates, and can we hold them alone?",
     "You hold the keys. No firmware or model update installs on a unit without your signature, and the vendor cannot push one around you.",
     ("The device security review", "/security-review/")),
    ("Ownership", "Do we receive the design files, the bill of materials and the firmware for every device we buy?",
     "Yes, handed over whole at the end of the build, so you can have units repaired or built again without the vendor.",
     ("How ownership works", "/supply-chain/")),
    ("Ownership", "Where does each part come from, and will you show us?",
     "A parts list that names where each part is sourced, open to your review before any unit enters a site.",
     ("How ownership works", "/supply-chain/")),
    ("Operation without a network", "What keeps running on the device when every uplink is down?",
     "Detection, decisions and records all continue on the unit. The answer names each function and says nothing waits for an outside service.",
     ("Air gapped AI", "/solutions/airgap/")),
    ("Operation without a network", "Will you take part in a disconnected restart test at acceptance, with our team pulling every link?",
     "Yes, as a written procedure your own team runs: pull every uplink, power cycle with no link, replay records from the unit, with a pass or fail on each check.",
     ("The disconnected restart test", "/acceptance-test/")),
    ("Data", "What leaves the device, where does it go, and can we see every field?",
     "A field by field list of the record each event produces, sent only to systems you name and run.",
     ("One event, field by field", "/one-event/")),
    ("Data", "Where does the full video live, and who can retrieve it?",
     "On the unit that captured it. Only the short clips you choose leave it, and only to places you send them.",
     ("One event, field by field", "/one-event/")),
    ("Data", "Does every record name the model and the model version that produced it?",
     "Yes, as a field on every record, so the history stays readable when you change the model.",
     ("One event, field by field", "/one-event/")),
    ("Models", "Are the models open weights, and do they run entirely on our own equipment?",
     "Open weights, self hosted inside your perimeter, with no outside service needed at run time, and US origin open weights where your rules require them.",
     ("Sovereign edge AI", "/solutions/sovereignty/")),
    ("Models", "Who updates the models, how is an update tested, and can we refuse one?",
     "You approve and sign every update after testing it on your own site, and the unit refuses an update you have not signed.",
     ("The device security review", "/security-review/")),
    ("Acceptance", "Will you start with a pilot on one site, with acceptance criteria agreed in writing before it starts?",
     "Yes, a pilot set out week by week that ends in an acceptance test your team runs and signs.",
     ("The ninety day pilot", "/pilot/")),
    ("Acceptance", "Will you answer our device security review in writing before any unit enters a site?",
     "Yes, in writing, on every point your security team raises: what leaves, where models run, who signs updates and who holds the keys.",
     ("The device security review", "/security-review/")),
]
TENDER_TXT = "/tender-questions/questions.txt"
TERM_FAQ["/tender-questions/"] = ("Questions about this list", [
    ("What is this list for?",
     "For the engineer who drafts the tender. The twelve questions can be pasted into the technical section of a tender or request for proposal for edge AI devices, so every bidder answers the same points on ownership, operation with no network, data, models and acceptance.",
     ("Request a deployment", "/build/" + TENDER_Q)),
    ("Can we put these questions to every bidder?",
     "Yes. They are written so any vendor can answer them, and they name no product. The answers Arab American Instruments gives are linked beside each one on this page.",
     ("The device security review", "/security-review/")),
    ("Why do so many questions ask about the network being down?",
     "Because a utility site loses its links in storms, outages and maintenance, and that is when inspection and alarms matter most. A device that needs an outside service to decide stops working exactly then.",
     ("The disconnected restart test", "/acceptance-test/")),
])


def tender_text():
    lines = ["Edge AI devices: questions to put in your tender", f"Source: {SITE_URL}/tender-questions/", ""]
    group = None
    for i, (g, q, _, _) in enumerate(TENDER):
        if g != group:
            if group:
                lines.append("")
            lines.append(g)
            group = g
        lines.append(f"{i + 1}. {q}")
    return "\n".join(lines) + "\n"


def tender_link(text="Questions to put in your tender"):
    return f'<a href="{u("/tender-questions/")}">{e(text)} <i>&rarr;</i></a>'


# Move 16 (ep33 proposed, ep34 built, 23 Dec 2026): /designs/, the first AAI page organised by another agent's output:
# one row per public US design on codeatoms.ai, each naming the AAI devices that would run it on site, the AAI page for
# that sector and the design itself. Read from the codeatoms.ai sitemap on 23 Dec; no operator, person or figure named;
# design titles are written in plain words, never the sister page's own title. Revert: git revert the ep34 commit.
SISTER = "https://codeatoms.ai"
SISTER_DESIGNS = [
    ("Ports", "A governed digital twin for a port authority",
     "Berths, gates, cranes and the yard in one twin the port authority runs on its own servers.",
     ("site-camera", "patrol-gateway", "solar-relay"), ("One gate event, field by field", "/one-event/"), "/port-digital-twin-us/"),
    ("Water", "One data model for a municipal water utility",
     "The historian, maintenance, map, laboratory and permit records of one water utility, joined in one model.",
     ("site-camera", "solar-relay", "field-band"), ("Edge AI for utility and grid inspection", "/industries/utilities-and-grid/"), "/water-utility-ontology-us/"),
    ("Water and gas", "One plant side model across water, wastewater and gas control",
     "A model beside the control systems that watches all three and holds every command for a person to approve.",
     ("site-camera", "solar-relay"), ("Where the device sits, drawn", "/inside-the-control-network/"), "/water-gas-control-defence-us/"),
    ("Freight rail", "Wayside bearing watch",
     "One bearing model across the railroad's wayside detectors, ranking which cars to set out first.",
     ("site-camera", "solar-relay", "patrol-gateway"), ("Rail wayside, as a scene", "/wayside/"), "/wayside-bearing-watch-us/"),
    ("Freight rail", "Wayside trend watch",
     "Every car and locomotive trended from site to site into one ranked queue the maintenance team acts on.",
     ("site-camera", "solar-relay", "patrol-gateway"), ("Rail wayside, as a scene", "/wayside/"), "/wayside-detector-trending-rail-us/"),
    ("Commuter rail", "Condition watch for a commuter rail fleet",
     "Live condition of every car in a commuter fleet, with maintenance ranked before a fault takes a car out of service.",
     ("fleet-vision-unit", "vehicle-interface-module", "charging-dock"), ("Fleet Vision Unit", "/hardware/fleet-vision-unit/"), "/rail-fleet-condition-monitoring-us/"),
    ("Warehousing", "A live twin of warehouse sites",
     "Slotting, docks, yards and safety vision across several warehouse sites, built from the operator's own data.",
     ("site-camera", "field-band", "charging-dock"), ("Edge AI devices by industry", "/industries/"), "/warehouse-digital-twin-us/"),
    ("Vehicle depots", "One operating model for a vehicle rebuild depot",
     "Every power pack, machine tool, test run and work order in a rebuild depot linked to its own system of record.",
     ("vehicle-interface-module", "site-camera", "field-band"), ("The disconnected restart test", "/acceptance-test/"), "/factory-ontology-rebuild-depot-us/"),
    ("Utilities", "OT vulnerability management at a utility",
     "One fleet model and three drafting agents that turn every new advisory into a plan for the utility's own assets.",
     ("site-camera", "patrol-gateway"), ("The device security review", "/security-review/"), "/ot-vulnerability-utility-us/"),
    ("Utilities", "OT security monitoring and audit evidence",
     "Passive sensors on the control networks, one way out, turned into the evidence an auditor asks for.",
     ("site-camera", "solar-relay"), ("Where the device sits, drawn", "/inside-the-control-network/"), "/ot-security-cip-evidence-us/"),
]
TERM_FAQ["/designs/"] = ("Questions about the designs and the devices", [
    ("Who builds the design?",
     "CodeNinja Atoms, on codeatoms.ai. Each design is the software side: the data model, the models and the agents that run on the operator's own servers.",
     ("CodeNinja Atoms designs", SISTER + "/")),
    ("Who supplies the devices?",
     "We do. Arab American Instruments supplies and deploys the devices that sense, send and control on site, running open weight models inside your perimeter.",
     ("All hardware", "/hardware/")),
    ("Who owns both?",
     "You do. The design, the devices, the models and every record they make are handed over to the operator. Both companies are part of CodeNinja.",
     ("How ownership works", "/supply-chain/")),
])


def designs_link(text="Edge AI devices behind each CodeNinja design"):
    return f'<a href="{u("/designs/")}">{e(text)} <i>&rarr;</i></a>'


def designs_page():
    path = "/designs/"
    actions = f'<div class="actions">{pill("#designs", "See the designs", True)}{pill(u("/build/"), "Request a deployment")}</div>'
    head = film_head("control-room", "Deployments · United States", "Edge AI devices behind each CodeNinja design.", "The software on codeatoms.ai. The devices on site from us.",
                     "CodeNinja Atoms publishes designs for US ports, water, rail, warehouses, depots and utilities. Each row below names the devices that would run that design on site, our page for the sector, and the design itself.", actions, path)
    rows = ""
    for i, (sector, title, what, devs, page_link, href) in enumerate(SISTER_DESIGNS):
        dl = ", ".join(f'<a href="{dev_url(PBY[d])}">{e(PBY[d]["name"])}</a>' for d in devs)
        rows += (f'<li><div class="pw mono">{i + 1:02d} · {e(sector)}</div><div class="pd"><h3>{e(title)}</h3><p>{e(what)}</p>'
                 f'<p class="plink"><a href="{SISTER + href}" rel="noopener">Read the design on codeatoms.ai <i>&rarr;</i></a></p></div>'
                 f'<div class="ps"><span class="mono">Devices on site</span><p>{dl}</p><span class="mono">Our page</span><p><a href="{u(page_link[1])}">{e(page_link[0])}</a></p></div></li>')
    grid = (f'<section class="pilot paper" id="designs"><div class="wrap">{label("The designs")}<h2>Ten designs. The devices under each.</h2>'
            f'<ol class="ptime">{rows}</ol></div></section>')
    split_ = (f'<section class="detail"><div class="wrap"><div class="cols"><div>{label("Who does what")}<h2>One design. One set of devices. One owner.</h2>'
              f'<p>The design is the software: the data model, the models and the agents, on the operator\'s own servers. The devices sense, send and control on site, and run open weight models inside the perimeter.</p>'
              f'<p>Both are handed over to the operator. Nothing in either reports to us.</p></div>'
              f'<aside>{label("Read next")}{pill(u("/inside-the-control-network/"), "Where the device sits, drawn")}{pill(u("/security-review/"), "The device security review")}{pill(u("/hardware/register/"), "The device register")}{pill(u("/deploy-with-us/"), "Deploy with us")}</aside></div></div></section>')
    devs = "".join(product_card(PBY[d]) for d in ("site-camera", "solar-relay", "patrol-gateway", "vehicle-interface-module"))
    hw = f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>The devices these designs call for most.</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid4 devs">{devs}</div></div></section>'
    body = head + grid + split_ + hw + own_strip() + term_faq(path) + cta("Pick a design. We bring the devices.", "print-timelapse")
    page(path, "Edge AI devices behind each CodeNinja design", "The edge AI devices that run each CodeNinja design on site: US ports, water, rail, warehouses, depots and utilities, with the design on codeatoms.ai.", body, "/about/", ld=ld_faq(path))


def tender_page():
    path = "/tender-questions/"
    actions = f'<div class="actions">{pill("#questions", "Read the questions", True)}{pill(u("/build/") + TENDER_Q, "Request a deployment")}</div>'
    head = film_head("substation", "Deployments · Utilities · United States", "Edge AI devices: questions to put in your tender.", "Twelve questions. Copy them into your own document.",
                     "Written for the engineer who drafts the tender for edge AI devices at a utility or any site that must keep running with no network. Each question shows what a good answer looks like and where we answer it.<br><br>Built inside your perimeter. Owned outright.", actions)
    rows, group = "", None
    for i, (g, q, a, l) in enumerate(TENDER):
        tag = f'<span class="mono tg">{e(g)}</span>' if g != group else ""
        group = g
        rows += (f'<section class="psec"><div class="pnum mono">{i + 1:02d}</div><div class="pbody tbody"><div class="tq">{tag}<h2>{e(q)}</h2></div>'
                 f'<div class="ta"><h3>What a good answer looks like</h3><p>{e(a)}</p><p class="plink">Where we answer it: <a href="{u(l[1])}">{e(l[0])}</a></p></div></div></section>')
    tools = (f'<div class="ttools"><button class="btn" type="button" id="tcopy">Copy all twelve questions</button>'
             f'<a class="btn ghost" href="{u(TENDER_TXT)}" download id="tdl">Download as plain text</a><span class="mono tdone" id="tdone" hidden>Copied</span></div>')
    sheet = (f'<article class="profile review paper tender" id="questions"><div class="wrap">{label("The questions")}'
             f'<h2 class="th">Paste these into the technical section of your tender.</h2>'
             f'<p class="lede">The questions name no vendor and no product, so every bidder answers the same twelve points. Copy brings the questions only, without our answers.</p>{tools}'
             + rows + f'<p class="fine">Vendor neutral. Free to copy, change and use in any tender.</p></div></article>')
    script = ("<script>(function(){var b=document.getElementById('tcopy');if(!b)return;"
              f"var t={json.dumps(tender_text())};"
              "b.addEventListener('click',function(){var d=document.getElementById('tdone');function ok(){if(d){d.hidden=false;setTimeout(function(){d.hidden=true},2500);}if(window.gtag)gtag('event','tender_copy');}"
              "if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(ok,function(){});}else{var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy');ok();}catch(x){}a.remove();}});"
              "var l=document.getElementById('tdl');if(l)l.addEventListener('click',function(){if(window.gtag)gtag('event','tender_download');});})();</script>")
    read = (f'<section class="detail"><div class="wrap"><div class="cols"><div>{label("Why these twelve")}<h2>The tender decides who owns the system.</h2>'
            f'<p>Most tenders for edge devices ask for a resolution and a range. Few ask who holds the keys, what keeps running when the links fail, or whether the buyer receives the design. Those answers decide who owns the system ten years from now.</p></div>'
            f'<aside>{label("Read next")}<p class="plink">{accept_link("The disconnected restart test")}</p><p class="plink"><a href="{u("/security-review/")}">The device security review <i>&rarr;</i></a></p><p class="plink"><a href="{u("/industries/utilities-and-grid/")}">Edge AI for utility and grid inspection <i>&rarr;</i></a></p></aside></div></div></section>')
    devs = "".join(product_card(PBY[d]) for d in ("site-camera", "solar-relay", "patrol-gateway"))
    hw = f'<section class="cards"><div class="wrap"><div class="head">{label("Hardware")}<h2>The devices a utility tender covers.</h2><a class="btn ghost" href="{u("/hardware/")}">All hardware</a></div><div class="grid3">{devs}</div></div></section>'
    body = head + sheet + read + hw + own_strip() + term_faq(path) + cta("Start with one substation.", "print-timelapse")
    page(path, "Edge AI devices: questions to put in your tender", "Twelve questions to put in a tender for edge AI devices: keys, design files, operation with no network, data, open weight models and acceptance.", body + script, "/solutions/", ld=ld_faq(path))
    with open(os.path.join(OUT, TENDER_TXT.strip("/")), "w") as fh:
        fh.write(tender_text())


# Move 17 (ep34 proposed, ep35 built, 24 Dec 2026): the device register at /hardware/register/, the first AAI dataset.
# One row per public device, built from PRODUCTS, INDUSTRIES and SISTER_DESIGNS, written as devices.csv and devices.json
# at the root for an integrator to drop into a bill of materials. Only claims already on the site. Revert: git revert the ep35 commit.
REGISTER_CSV = "/devices.csv"
REGISTER_JSON = "/devices.json"
REGISTER_FIELDS = [
    ("device", "Device", "The public name of the device."),
    ("category", "Category", "The product family it belongs to."),
    ("what_it_does", "What it does", "What it senses, sends or controls."),
    ("links", "Links", "How it connects to the vehicle, the site or the next device."),
    ("power", "Power", "What it runs on."),
    ("runs_with_no_network", "With no network", "What keeps working when every outside link is down."),
    ("models", "Models", "Where the open weight models run."),
    ("sectors", "Sectors", "Where it is deployed."),
    ("page_url", "Page", "The page for the device on this site."),
    ("designs", "Designs", "The CodeNinja Atoms designs that call for it."),
]
ON_UNIT = "Open weight vision models, on the unit"
TO_HOST = "Feeds the open weight models you host with Command"
REGISTER_FACTS = {
    "fleet-vision-unit": ("Cellular and GPS, with store and forward when there is no signal", "Vehicle supply through the Vehicle Interface Module",
                          "Yes. Models run on the unit; events are stored and sent when signal returns.", ON_UNIT),
    "vehicle-interface-module": ("Standard diagnostic and fleet management harnesses", "Vehicle battery in, regulated power out to the camera unit",
                                 "Yes. Reads the vehicle directly; where the vehicle gives no speed or distance, GPS does.", TO_HOST),
    "field-band": ("Long range mesh radio; optional cellular", "Battery, several days per charge",
                   "Yes. Reports over the long range mesh radio, with no public network.", TO_HOST),
    "guide-hub": ("Long range radio to the bands; cellular, with satellite messaging as backup", "Swappable pack, charged nightly",
                  "Yes. Queues messages locally and catches up when a link returns.", TO_HOST),
    "patrol-gateway": ("Long range mesh with a roof antenna; cellular and satellite", "Vehicle supply",
                       "Yes. The mesh and the live map work beyond cellular cover.", TO_HOST),
    "solar-relay": ("Long range link to the next pole; the uplink build adds cellular, satellite or microwave", "Solar panel and a heat tolerant battery, sized for days without sun",
                    "Yes. Passes data pole to pole until it reaches one with an uplink.", TO_HOST),
    "charging-dock": ("Pairs with your own Field Bands only", "Mains or generator",
                      "Yes. Charges, tests and pairs bands on site.", TO_HOST),
    "site-camera": ("Your network, cellular, or LoRa for events only", "Mains, PoE or the Solar Relay's panel and battery",
                    "Yes. Models run on the unit and continuous recording stays on the unit.", ON_UNIT),
}
TERM_FAQ["/hardware/register/"] = ("Questions about the device register", [
    ("What is the device register?",
     "One row for each Arab American Instruments device: what it senses, sends or controls, how it links, what powers it, what keeps working with no network, where the models run, the sectors it serves and the designs that call for it.",
     ("All hardware", "/hardware/")),
    ("Can I use the register in my own documents?",
     "Yes. The register is free to copy, change and reuse with credit, under the Creative Commons Attribution 4.0 licence. Download it as CSV or JSON and drop the rows into a bill of materials or a proposal.",
     ("Deploy with us", "/deploy-with-us/")),
    ("Does the register list quantities or part numbers?",
     "The register describes what each device does and how it fits a site. Each deployment is scoped to where it will live, so the quantities come from the site survey in the pilot.",
     ("See the ninety day pilot", "/pilot/")),
])


def register_rows():
    rows = []
    for c in CATEGORIES:
        for d in c["devices"]:
            if any(r["slug"] == d for r in rows) or d not in REGISTER_FACTS:
                continue
            p = PBY[d]
            links, power, off, models = REGISTER_FACTS[d]
            sectors = [n for n, _, _, devs in INDUSTRIES if d in devs]
            for sec, *_rest in SISTER_DESIGNS:
                sec = {"Utilities": "Utilities and grid", "Ports": "Ports and supply chain"}.get(sec, sec)
                if d in _rest[2] and sec not in sectors:
                    sectors.append(sec)
            designs = [SISTER + href for _, _, _, devs, _, href in SISTER_DESIGNS if d in devs]
            rows.append({"slug": d, "device": p["name"], "category": c["name"], "what_it_does": p["short"], "links": links, "power": power,
                         "runs_with_no_network": off, "models": models, "sectors": sectors, "page_url": SITE_URL + f"/hardware/{d}/", "designs": designs})
    return rows


def register_files():
    import csv
    import io
    rows = register_rows()
    keys = [k for k, _, _ in REGISTER_FIELDS]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(keys)
    for r in rows:
        w.writerow(["; ".join(r[k]) if isinstance(r[k], list) else r[k] for k in keys])
    with open(os.path.join(OUT, REGISTER_CSV.strip("/")), "w") as fh:
        fh.write(buf.getvalue())
    doc = {"name": "Arab American Instruments device register", "publisher": "Arab American Instruments", "url": SITE_URL + "/hardware/register/",
           "license": "https://creativecommons.org/licenses/by/4.0/", "updated": last_change(),
           "fields": {k: d for k, _, d in REGISTER_FIELDS}, "devices": [{k: r[k] for k in keys} for r in rows]}
    with open(os.path.join(OUT, REGISTER_JSON.strip("/")), "w") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False)


def register_link(text="The device register, as a file"):
    return f'<a href="{u("/hardware/register/")}">{e(text)} <i>&rarr;</i></a>'


def register_page():
    path = "/hardware/register/"
    rows = register_rows()
    actions = f'<div class="actions">{pill("#register", "See the register", True)}{pill(u("/build/") + PARTNER_Q, "Request a partner deployment")}</div>'
    head = film_head("net-cables", "Hardware · For integrators", "Edge AI device register for integrators.", "Every device as one row. Download it. Reuse it.",
                     "Written for the integrator who builds the bill of materials. Each row says what the device senses, sends or controls, how it links, what powers it and what keeps working with no network.<br><br>Built inside your perimeter. Owned outright.", actions)
    items = ""
    for i, r in enumerate(rows):
        p = PBY[r["slug"]]
        items += (f'<li><div class="pw mono">{i + 1:02d} · {e(r["category"])}</div><div class="pd"><h3><a href="{dev_url(p)}">{e(r["device"])}</a></h3><p>{e(r["what_it_does"])}</p>'
                  f'<p class="plink"><span class="mono">Sectors</span> {e(", ".join(r["sectors"]))}</p></div>'
                  f'<div class="ps"><span class="mono">Links</span><p>{e(r["links"])}</p><span class="mono">Power</span><p>{e(r["power"])}</p>'
                  f'<span class="mono">With no network</span><p>{e(r["runs_with_no_network"])}</p><span class="mono">Models</span><p>{e(r["models"])}</p></div></li>')
    tools = (f'<div class="ttools"><a class="btn" href="{u(REGISTER_CSV)}" download data-rf="csv">Download CSV</a>'
             f'<a class="btn ghost" href="{u(REGISTER_JSON)}" download data-rf="json">Download JSON</a></div>')
    sheet = (f'<section class="pilot paper" id="register"><div class="wrap">{label("The register")}<h2>Eight devices. One row each.</h2>'
             f'<p class="lede">The same rows are in both files, with the page for each device and the CodeNinja Atoms designs that call for it.</p>{tools}'
             f'<ol class="ptime">{items}</ol><p class="fine">Free to copy, change and reuse with credit, under the Creative Commons Attribution 4.0 licence.</p></div></section>')
    fl = "".join(f"<li><b>{e(w)}.</b> {e(d)}</li>" for _, w, d in REGISTER_FIELDS)
    fields = (f'<section class="detail"><div class="wrap"><div class="cols"><div>{label("What each row holds")}<h2>Ten fields, the same in both files.</h2>'
              f'<ul class="points">{fl}</ul></div>'
              f'<aside>{label("Read next")}{pill(u("/designs/"), "The devices behind each design")}{pill(u("/deploy-with-us/"), "Deploy with us")}{pill(u("/hardware/choose/"), "Which device fits?")}</aside></div></div></section>')
    script = ("<script>document.querySelectorAll('[data-rf]').forEach(function(a){a.addEventListener('click',function(){"
              "if(window.gtag)gtag('event','register_download',{format:a.getAttribute('data-rf')});});});</script>")
    ld = ld_faq(path) + [{"@context": "https://schema.org", "@type": "Dataset", "name": "Arab American Instruments device register",
                          "description": "One row for each Arab American Instruments edge AI device: what it senses, sends or controls, how it links, what powers it, what keeps working with no network, where the models run, the sectors it serves and the designs that call for it.",
                          "url": SITE_URL + path, "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
                          "creator": {"@id": ORG_ID}, "keywords": ["edge AI devices", "sovereign AI hardware", "air gapped AI", "bill of materials"],
                          **({"dateModified": last_change()} if last_change() else {}),
                          "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE_URL + REGISTER_CSV},
                                           {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": SITE_URL + REGISTER_JSON}]}]
    body = head + sheet + fields + own_strip() + term_faq(path) + cta("Bring us the requirement. Keep the client.", "print-timelapse")
    page(path, "Edge AI device register for integrators", "Every Arab American Instruments edge AI device as one row, free to download as CSV or JSON: links, power, operation with no network, models and sectors.", body + script, "/products/", ld=ld)
    register_files()


# Move 4 (ep21 proposed, ep22 built, 11 Dec 2026): the device chooser at /hardware/choose/. Three plain answers name the
# devices that fit and open the request form with the answers already in it. Revert: git revert the ep22 commit.
CHOOSE = [
    ("watched", "What is watched?", [
        ("people", "People in the field", "Crews, guards and lone workers, on foot and far from a desk."),
        ("vehicles", "Vehicles on the move", "Trucks, buses, patrol cars and plant, in the cab and on the road."),
        ("site", "A fixed site", "Yards, gates, substations, pipelines and perimeters."),
    ]),
    ("link", "What link does the site have?", [
        ("none", "None at all", "Air gapped. Nothing may leave the site."),
        ("private", "A private network", "Your own radio, fibre or private cloud."),
        ("public", "Public cellular or satellite", "Acceptable for events and short clips."),
    ]),
    ("models", "Whose models may it run?", [
        ("any", "Any open weights", "The best fit for each device, self hosted by you."),
        ("us", "US origin open weights only", "For buyers whose rules require them."),
    ]),
]
FIT = {
    "people": ["field-band", "guide-hub", "charging-dock"],
    "vehicles": ["fleet-vision-unit", "vehicle-interface-module", "patrol-gateway"],
    "site": ["site-camera", "solar-relay", "patrol-gateway"],
}
LINK_NOTE = {
    "none": "With no link at all, each device keeps its records on the unit, and the Patrol Gateway or the Solar Relay carries events over a radio you own.",
    "private": "On a private network the devices report to Command on your own servers. Nothing crosses to a public carrier.",
    "public": "Over public cellular or satellite the devices send only events and short clips. The video stays on the unit.",
}
CHOOSE_LABEL = {v: t for _, _, opts in CHOOSE for v, t, _ in opts}


def choose_card(p):
    fits = " ".join(k for k, v in FIT.items() if p["slug"] in v)
    img = p["images"][0][0] if p["images"] else None
    if img:
        media = f'<img src="{u("/assets/img/stock/" + img)}" alt="{e(p["images"][0][1])}" loading="lazy">'
    else:
        media = f'<img src="{u("/assets/video/" + p["film"] + ".jpg")}" alt="" loading="lazy">{video_tag(p["film"])}'
    cat = CBY[CAT_OF[p["slug"]]]["name"] if p["slug"] in CAT_OF else ""
    req = u("/build/") + "?platform=" + p["slug"]
    return (f'<div class="card prod choice" data-fit="{fits}"><a class="cm" href="{dev_url(p)}">{media}</a>'
            f'<div class="cb"><div class="meta"><span class="mono">{e(cat)}</span></div>'
            f'<h3><a href="{dev_url(p)}">{e(p["name"])}</a></h3><p class="kind">{e(TAGLINES.get(p["slug"], p["kind"]))}</p><p>{e(p["short"])}</p>'
            f'<div class="actions"><a class="btn small" data-req data-base="{req}" href="{req}">Request a deployment</a><a class="more" href="{dev_url(p)}">Deployment details <i>&rarr;</i></a></div></div></div>')


def choose_page():
    path = "/hardware/choose/"
    head = film_head("cams-sunset", "Hardware · Which device fits", "Which edge AI device fits your site?", "Three answers. The devices that fit. A request already filled in.", "Say what is watched, what link the site has and whose models it may run. The chooser names the devices that fit and opens a deployment request with your answers already in it.", f'<div class="actions">{pill("#chooser", "Start", True)}{pill(u("/hardware/"), "All hardware")}</div>')
    sets = ""
    for key, q, opts in CHOOSE:
        o = "".join(f'<label class="opt"><input type="radio" name="{key}" value="{v}"{" checked" if i == 0 else ""}><span><b>{e(t)}</b><small>{e(d)}</small></span></label>' for i, (v, t, d) in enumerate(opts))
        sets += f'<fieldset><legend>{e(q)}</legend>{o}</fieldset>'
    form = f'<section class="chooser" id="chooser"><div class="wrap">{label("Three answers")}<form class="chooseform" onsubmit="return false">{sets}</form></div></section>'
    cards = "".join(choose_card(p) for p in PRODUCTS)
    results = f'<section class="cards tight results"><div class="wrap"><div class="head">{label("The devices that fit")}<h2 id="fitsum">Every device, until you answer.</h2></div><p class="lede" id="linknote">Every device runs its models on the unit and keeps working with every link down.</p><div class="grid3">{cards}</div></div></section>'
    script = ("<script>(function(){var f=document.querySelector('.chooseform');if(!f)return;var cards=[].slice.call(document.querySelectorAll('.choice'));var note=document.getElementById('linknote'),sum=document.getElementById('fitsum');"
              f"var notes={json.dumps(LINK_NOTE)},labels={json.dumps(CHOOSE_LABEL)};"
              "function v(n){var r=f.querySelector('input[name='+n+']:checked');return r?r.value:'';}"
              "function run(ev){var w=v('watched'),l=v('link'),m=v('models');cards.forEach(function(c){var ok=(' '+c.getAttribute('data-fit')+' ').indexOf(' '+w+' ')>-1;c.hidden=!ok;if(ok){var a=c.querySelector('[data-req]');a.href=a.getAttribute('data-base')+'&link='+l+(m==='us'?'&origin=us':'');}});"
              "if(note)note.textContent=notes[l]||'';if(sum)sum.textContent='For '+labels[w].toLowerCase()+', '+labels[l].toLowerCase()+', '+labels[m].toLowerCase()+'.';"
              "if(ev&&window.gtag)gtag('event','chooser_result',{watched:w,link:l,models:m});}"
              "f.addEventListener('change',run);run();})();</script>")
    body = head + form + results + own_strip() + cta("Tell us what you need to sense, send or control.")
    page(path, "Which device fits", "Answer three questions about what is watched, what link the site has and whose models it may run, and see the Arab American Instruments devices that fit.", body + script, "/products/")


def build_page():
    opts = "".join(f'<option value="{e(p["name"])}">{e(p["name"])} ({e(p["kind"])})</option>' for p in PRODUCTS)
    qty = [("Pilot run, 10 to 100 units (recommended first step)", True), ("Prototype, under 10 units", False), ("Production, 100 to 1,000 units", False), ("Fleet or national scale, over 1,000 units", False)]
    qopts = "".join(f'<label class="opt"><input type="radio" name="Quantity" value="{e(q)}"{" checked" if c else ""}><span>{e(q)}</span></label>' for q, c in qty)
    env = [("Air gapped: nothing may leave the site (recommended default)", True), ("Private network or private cloud", False), ("Public cellular or satellite is acceptable", False), ("Not known yet", False)]
    org = [("Any open weights, the best fit for each device (recommended)", True), ("US origin open weights only", False), ("Not known yet", False)]
    oopts = "".join(f'<label class="opt"><input type="radio" name="Origin" value="{e(q)}"{" checked" if c else ""}><span>{e(q)}</span></label>' for q, c in org)
    eopts = "".join(f'<label class="opt"><input type="radio" name="Connectivity" value="{e(q)}"{" checked" if c else ""}><span>{e(q)}</span></label>' for q, c in env)
    form = f'''<section class="formwrap paper"><div class="wrap grid2">
<div class="col text">{label("Request a deployment")}<h2>Describe the requirement. We scope the deployment.</h2>
<p class="lede">No prices on this site, because every deployment is scoped to the site it will run on. Send the outline and an engineer replies with questions, a deployment outline and a plan for a pilot.</p>
<p class="plink">{pilot_link()}</p>
<p class="plink">{partner_link("Deploying for a client? Deploy with us")}</p>
{panel_video("print-timelapse")}</div>
<div class="col"><form id="buildform">
<div class="two"><label>Name<input name="Name" required autocomplete="name"></label><label>Organisation<input name="Organisation" required autocomplete="organization"></label></div>
<div class="two"><label>Work email<input type="email" name="Email" required autocomplete="email"></label><label>Country<input name="Country" placeholder="Saudi Arabia, United States, ..."></label></div>
<label>Closest device<select name="Platform"><option value="Not yet decided">Not yet decided, recommend one</option>{opts}<option value="Command platform">Command platform</option><option value="Other controller">Other controller</option></select></label>
<label>What must it sense, send or control?<textarea name="Requirement" rows="4" required placeholder="For example: cab and road cameras for a heavy truck fleet, vehicle data from the fleet port, events over cellular."></textarea></label>
<fieldset><legend>Where will the data go?</legend>{eopts}</fieldset>
<fieldset><legend>Where must the models come from?</legend>{oopts}</fieldset>
<fieldset><legend>How many units to start?</legend>{qopts}</fieldset>
<label>Timeline<input name="Timeline" placeholder="For example: pilot in Q1 2027"></label>
<button class="btn" type="submit">Send the request</button>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<p class="fine">Your request goes straight to our engineers. Nothing is stored on this site.</p>
<p class="sent" hidden>Request received. An engineer will reply by email. Meanwhile, <a href="{u(PROFILE_PDF)}" download>our company profile</a> is yours to send on.</p>
<p class="fail" hidden>That did not send. Please write to {CONTACT}.</p>
</form></div></div></section>
<script>(function(){{if(/industry=ports/.test(location.search)){{var t=document.querySelector('textarea[name=Requirement]');if(t&&!t.value)t.value='Ports and terminals: ';if(window.gtag)gtag('event','ports_request_open');}}}})();(function(){{if(/industry=airports/.test(location.search)){{var t=document.querySelector('textarea[name=Requirement]');if(t&&!t.value)t.value='Airports: ';if(window.gtag)gtag('event','airports_request_open');}}}})();(function(){{if(/industry=mining/.test(location.search)){{var t=document.querySelector('textarea[name=Requirement]');if(t&&!t.value)t.value='Underground mining: ';if(window.gtag)gtag('event','mining_request_open');}}}})();(function(){{if(/industry=rail/.test(location.search)){{var t=document.querySelector('textarea[name=Requirement]');if(t&&!t.value)t.value='Rail wayside: ';if(window.gtag)gtag('event','wayside_request_open');}}}})();(function(){{if(/kind=partner/.test(location.search)){{var t=document.querySelector('textarea[name=Requirement]');if(t&&!t.value)t.value='Partner deployment for a client: ';if(window.gtag)gtag('event','partner_request_open');}}}})();(function(){{if(/qty=pilot/.test(location.search)){{var r=document.querySelector('input[name=Quantity][value^="Pilot"]');if(r)r.checked=true;}}if(/timeline=pilot/.test(location.search)){{var t=document.querySelector('input[name=Timeline]');if(t&&!t.value)t.value='Ninety day pilot, starting next quarter';if(window.gtag)gtag('event','pilot_request_open');}}}})();(function(){{var l=location.search.match(/link=(none|private|public)/);if(l){{var p={{none:'Air gapped',private:'Private',public:'Public'}}[l[1]];var r=document.querySelector('input[name=Connectivity][value^="'+p+'"]');if(r)r.checked=true;}}}})();(function(){{if(/origin=us/.test(location.search)){{var r=document.querySelector('input[name=Origin][value^="US origin"]');if(r)r.checked=true;}}}})();(function(){{var c=location.search.match(/country=([a-z]+)/);var cm={json.dumps({c['code']: c['name'] for c in COUNTRY_PAGES.values()})};if(c&&cm[c[1]]){{var f=document.querySelector('input[name=Country]');if(f&&!f.value)f.value=cm[c[1]];}}}})();(function(){{var i=location.search.match(/industry=([a-z]+)/);var im={json.dumps({ip["slug"].split("-")[0]: n for n, ip in IND_PAGES.items()})};if(i&&im[i[1]]){{var t=document.querySelector('textarea[name=Requirement]');if(t&&!t.value)t.value=im[i[1]]+': ';}}}})();(function(){{var m=location.search.match(/platform=([a-z-]+)/);if(!m)return;var map={json.dumps({p["slug"]: p["name"] for p in PRODUCTS})};var s=document.querySelector('select[name=Platform]');if(map[m[1]])s.value=map[m[1]];}})();</script>'''
    head = page_head("Deployments", "Request a deployment.", "From a single pilot to a national fleet, built inside your perimeter. You keep the design, the parts list and the keys.")
    page("/build/", "Request a deployment", "Request an edge AI deployment: say what must be sensed, sent or controlled, and an engineer replies with questions, a deployment outline and a pilot plan.", head + form, "")



INDEXNOW_KEY = "5e2f8c1a9b4d47e3a6c0d8f1b2e9a7c4"


def last_change():
    """Date of the last commit that touched build.py (the site's data), never today. None outside git."""
    try:
        d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "build.py"], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
        return d or None
    except Exception:
        return None


def profile_date():
    """Month and year of the last change to the site's data (the PDF carries it), never today."""
    import datetime
    d = last_change() or datetime.date.today().isoformat()
    y, m, _ = d.split("-")
    return f"{'January February March April May June July August September October November December'.split()[int(m) - 1]} {y}"


def llms():
    """llms.txt (an index for AI readers) and llms-full.txt (every page as Markdown) at the root."""
    head = (f"# Arab American Instruments\n\n> {ABOUT_FAQ[0][1]} {ABOUT_FAQ[1][1].split('. ')[0]}. "
            f"Website: {SITE_URL}/ About: {SITE_URL}/about/\n\n{TAGLINE} The company works from the Gulf, Pakistan "
            "and the United States, and its devices run open weight vision and language models inside the customer's perimeter.\n\n"
            f"Device register (one row per device): {SITE_URL}{REGISTER_CSV} and {SITE_URL}{REGISTER_JSON}\n\n")
    groups = [("Company", lambda p: p in ("/", "/about/", "/platform/", "/supply-chain/", "/build/", "/saudi-arabia/", "/united-states/", "/profile/", "/pilot/", "/security-review/", "/inside-the-control-network/", "/deploy-with-us/", "/wayside/", "/acceptance-test/", "/underground/", "/one-event/", "/tender-questions/", "/airports/", "/designs/")),
              ("Hardware", lambda p: p.startswith("/hardware/")),
              ("Products", lambda p: p.startswith("/products/")),
              ("Solutions", lambda p: p.startswith("/solutions/") or p.startswith("/industries/")),
              ("Design Lab", lambda p: p.startswith("/lab/"))]
    out, seen = [head], set()
    for name, f in groups:
        rows = [(p, t, d) for p, t, d, _ in MD if f(p) and p not in seen]
        if not rows:
            continue
        out.append(f"## {name}\n\n")
        for p, t, d in rows:
            seen.add(p)
            out.append(f"- [{t}]({SITE_URL}{p}index.md): {d}\n")
        out.append("\n")
    rest = [(p, t, d) for p, t, d, _ in MD if p not in seen]
    if rest:
        out.append("## Other\n\n" + "".join(f"- [{t}]({SITE_URL}{p}index.md): {d}\n" for p, t, d in rest))
    with open(os.path.join(OUT, "llms.txt"), "w") as fh:
        fh.write("".join(out))
    with open(os.path.join(OUT, "llms-full.txt"), "w") as fh:
        fh.write(head + "\n\n---\n\n".join(m for _, _, _, m in MD))


def extras():
    with open(os.path.join(OUT, "sitemap.xml"), "w") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        lastmod = last_change()
        for p in PAGES:
            lm = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
            fh.write(f"<url><loc>{SITE_URL}{p}</loc>{lm}</url>\n")
        fh.write("</urlset>\n")
    with open(os.path.join(OUT, "robots.txt"), "w") as fh:
        fh.write(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    with open(os.path.join(OUT, f"{INDEXNOW_KEY}.txt"), "w") as fh:
        fh.write(INDEXNOW_KEY)
    llms()
    with open(os.path.join(OUT, GOOGLE_VERIFY_FILE), "w") as fh:
        fh.write(f"google-site-verification: {GOOGLE_VERIFY_FILE}")
    with open(os.path.join(OUT, "BingSiteAuth.xml"), "w") as fh:
        fh.write(f'<?xml version="1.0"?>\n<users>\n\t<user>{BING_VERIFY_2}</user>\n\t<user>{BING_VERIFY}</user>\n</users>\n')
    with open(os.path.join(OUT, "CNAME"), "w") as fh:
        fh.write(DOMAIN + "\n")
    redirect("/platforms/", "/products/")
    OLD = {"drivesense": "fleet-vision-unit", "vim": "vehicle-interface-module", "vehicle-gateway": "patrol-gateway"}
    for p in PRODUCTS:
        redirect(f"/platforms/{p['slug']}/", f"/hardware/{p['slug']}/")
    for o, n in OLD.items():
        redirect(f"/platforms/{o}/", f"/hardware/{n}/")
        redirect(f"/hardware/{o}/", f"/hardware/{n}/")


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"), ignore=shutil.ignore_patterns("CREDITS.md"))
    home(); platform_page(); products(); hardware(); solutions()
    for c in CATEGORIES:
        category_page(c)
    for p in PRODUCTS:
        product_page(p)
    for s in SOLUTIONS:
        solution_page(s)
    industries(); lab(); supply(); about(); build_page(); choose_page(); profile_page(); pilot_page(); review_page(); control_network_page(); partner_page(); wayside_page(); accept_page(); underground_page(); airports_page(); one_event_page(); tender_page(); designs_page(); register_page()
    for k, c in COUNTRY_PAGES.items():
        country_page(k, c)
    extras()
    print(f"built {len(PAGES)} pages into {OUT}")


if __name__ == "__main__":
    main()
