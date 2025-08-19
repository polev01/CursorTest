import os
import random
import string
import xml.etree.ElementTree as ET
from PIL import Image
from io import BytesIO

# Define the output folder
MAP_NUMBER = 2
TOPIC_NUMBER = 10
OUTPUT_FOLDER = r"D:\Python\Astoria_Script\Slava_150Kb_remove2"

# Create the output folder if it doesn't exist
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)


# Function to generate a random ID
def generate_random_id(size=8):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=size))


# Function to generate random text
def generate_random_text(size):
    return ''.join(random.choices(string.ascii_letters + string.digits + ' ', k=size))


# Function to generate random table content
def generate_random_table(rows, cols):
    table = ET.Element("table")
    tgroup = ET.SubElement(table, "tgroup", cols=str(cols))
    for col in range(cols):
        ET.SubElement(tgroup, "colspec", colname=f"col{col + 1}")
    tbody = ET.SubElement(tgroup, "tbody")
    for row in range(rows):
        row_elem = ET.SubElement(tbody, "row")
        for col in range(cols):
            entry = ET.SubElement(row_elem, "entry")
            entry.text = generate_random_text(10)
    return table


# Function to create a random JPEG image of approximately 50 KB
def create_random_image(filepath):
    width, height = 100, 100
    target_size = 20 * 1024  # 20 KB
    while True:
        image = Image.new('RGB', (width, height),
                          (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)))
        buffer = BytesIO()
        image.save(buffer, format="JPEG")
        size = buffer.tell()
        if size >= target_size:
            with open(filepath, "wb") as f:
                f.write(buffer.getvalue())
            break
        width += 10
        height += 10


# Function to create a topic with unique IDs for paragraphs, add conrefs, and add xrefs
def create_topic(topic_id, title, image_filename, conref_targets=None, xref_target=None):
    topic_elem = ET.Element("topic")
    topic_elem.set("id", topic_id)

    title_elem = ET.SubElement(topic_elem, "title")
    title_elem.text = title

    body_elem = ET.SubElement(topic_elem, "body")

    current_size = len(ET.tostring(topic_elem, encoding='utf-8'))
    target_size = 150 * 1024  # 150 KB

    paragraph_ids = []

    # Create content with unique IDs
    while current_size < target_size:
        if random.choice([True, False]):
            p_id = generate_random_id()
            p_elem = ET.SubElement(body_elem, "p", id=p_id)
            p_elem.text = generate_random_text(1000)
            paragraph_ids.append(p_id)
        else:
            table_elem = generate_random_table(5, 3)
            body_elem.append(table_elem)

        current_size = len(ET.tostring(topic_elem, encoding='utf-8'))

    # Add conrefs if applicable
    if conref_targets:
        for i, target in enumerate(conref_targets):
            p_elem = ET.SubElement(body_elem, "p")
            p_elem.set("conref", f"{target['filename']}#{target['topic_id']}/{target['paragraph_id']}")

    # Add xref if applicable (and not the last topic)
    if xref_target and 'xref' in xref_target:
        xref_p_elem = ET.SubElement(body_elem, "p")
        xref_elem = ET.SubElement(xref_p_elem, "xref")
        xref_elem.set("href", xref_target)

    # Add an image reference
    image_elem = ET.SubElement(body_elem, "image")
    image_elem.set("href", image_filename)

    return topic_elem, paragraph_ids


# Function to create a map with 10 topics
def create_map(map_id, map_index):
    map_elem = ET.Element("map")

    title_elem = ET.SubElement(map_elem, "title")
    title_elem.text = f"Map {map_index}"

    prev_topic_id = None
    prev_paragraph_ids = []

    for i in range(1, TOPIC_NUMBER):
        topic_id = f"topic_{map_index}_{i}"
        topicref_elem = ET.SubElement(map_elem, "topicref")
        topicref_elem.set("href", f"{topic_id}.dita")
        topicref_elem.set("type", "topic")

        topicref_title_elem = ET.SubElement(topicref_elem, "topicmeta")
        navtitle_elem = ET.SubElement(topicref_title_elem, "navtitle")
        navtitle_elem.text = f"Topic {map_index}_{i}"

        image_filename = f"image_{map_index}_{i}.jpg"
        create_random_image(os.path.join(OUTPUT_FOLDER, image_filename))

        conref_targets = [
            {
                "filename": f"topic_{map_index}_{i - 1}.dita",
                "topic_id": f"topic_{map_index}_{i - 1}",
                "paragraph_id": pid
            } for pid in prev_paragraph_ids
        ] if prev_paragraph_ids else None

        xref_target = f"topic_{map_index}_{i + 1}.dita" if i < 10 else None

        topic_elem, paragraph_ids = create_topic(topic_id, f"Topic {map_index}_{i} Title", image_filename,
                                                 conref_targets, xref_target)

        with open(os.path.join(OUTPUT_FOLDER, f"{topic_id}.dita"), "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write('<!DOCTYPE topic PUBLIC "-//OASIS//DTD DITA Topic//EN" "topic.dtd">\n')
            f.write(ET.tostring(topic_elem, encoding="unicode"))

        prev_topic_id = topic_id
        prev_paragraph_ids = paragraph_ids

    map_filename = f"map_{map_index}.ditamap"
    with open(os.path.join(OUTPUT_FOLDER, map_filename), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<!DOCTYPE map PUBLIC "-//OASIS//DTD DITA Map//EN" "map.dtd">\n')
        f.write(ET.tostring(map_elem, encoding="unicode"))

    return map_filename


# Create bookmap element
bookmap_elem = ET.Element("bookmap")

for i in range(1, MAP_NUMBER):
    mapref_elem = ET.SubElement(bookmap_elem, "mapref")
    map_filename = create_map(f"map_{i}", i)
    mapref_elem.set("href", map_filename)

with open(os.path.join(OUTPUT_FOLDER, "bookmap.ditamap"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    f.write('<!DOCTYPE bookmap PUBLIC "-//OASIS//DTD DITA BookMap//EN" "bookmap.dtd">\n')
    f.write(ET.tostring(bookmap_elem, encoding="unicode"))
