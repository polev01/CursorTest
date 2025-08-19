import os
import random
import string
import xml.etree.ElementTree as ET
from PIL import Image
from io import BytesIO
from typing import List, Dict, Optional, Tuple
import math

# Constants
MAP_NUMBER = 2
TOPIC_NUMBER = 10
OUTPUT_FOLDER = r"D:\Python\Astoria_Script\Slava_150Kb_remove_opty"

# Size constants
TARGET_TOPIC_SIZE = 150 * 1024  # 150 KB
TARGET_IMAGE_SIZE = 20 * 1024   # 20 KB
PARAGRAPH_TEXT_SIZE = 1000
TABLE_ROWS = 5
TABLE_COLS = 3
RANDOM_ID_SIZE = 8

# XML headers
XML_HEADER = '<?xml version="1.0" encoding="UTF-8"?>\n'
TOPIC_DOCTYPE = '<!DOCTYPE topic PUBLIC "-//OASIS//DTD DITA Topic//EN" "topic.dtd">\n'
MAP_DOCTYPE = '<!DOCTYPE map PUBLIC "-//OASIS//DTD DITA Map//EN" "map.dtd">\n'
BOOKMAP_DOCTYPE = '<!DOCTYPE bookmap PUBLIC "-//OASIS//DTD DITA BookMap//EN" "bookmap.dtd">\n'

# Pre-computed character sets for better performance
ID_CHARS = string.ascii_lowercase + string.digits
TEXT_CHARS = string.ascii_letters + string.digits + ' '

# Create the output folder if it doesn't exist
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def generate_random_id(size: int = RANDOM_ID_SIZE) -> str:
    """Generate a random ID with specified size."""
    return ''.join(random.choices(ID_CHARS, k=size))


def generate_random_text(size: int) -> str:
    """Generate random text with specified size."""
    return ''.join(random.choices(TEXT_CHARS, k=size))


def generate_random_table(rows: int = TABLE_ROWS, cols: int = TABLE_COLS) -> ET.Element:
    """Generate a random table with specified dimensions."""
    table = ET.Element("table")
    tgroup = ET.SubElement(table, "tgroup", cols=str(cols))
    
    # Create column specifications
    for col in range(cols):
        ET.SubElement(tgroup, "colspec", colname=f"col{col + 1}")
    
    tbody = ET.SubElement(tgroup, "tbody")
    
    # Create rows and entries
    for _ in range(rows):
        row_elem = ET.SubElement(tbody, "row")
        for _ in range(cols):
            entry = ET.SubElement(row_elem, "entry")
            entry.text = generate_random_text(10)
    
    return table


def calculate_image_dimensions(target_size: int) -> Tuple[int, int]:
    """
    Calculate optimal image dimensions to achieve target file size.
    Uses empirical formula based on JPEG compression characteristics.
    """
    # Empirical formula: size ≈ width * height * compression_factor
    # For JPEG with random colors, compression_factor ≈ 0.15
    compression_factor = 0.15
    total_pixels = target_size / compression_factor
    
    # Use square aspect ratio for simplicity
    side_length = int(math.sqrt(total_pixels))
    
    # Ensure minimum size and round to nearest 10
    side_length = max(100, (side_length // 10) * 10)
    
    return side_length, side_length


def create_random_image(filepath: str, target_size: int = TARGET_IMAGE_SIZE) -> None:
    """Create a random JPEG image of approximately target size."""
    try:
        width, height = calculate_image_dimensions(target_size)
        
        # Generate random color
        color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        image = Image.new('RGB', (width, height), color)
        
        # Add some noise to make compression more realistic
        pixels = image.load()
        for x in range(0, width, 10):
            for y in range(0, height, 10):
                noise_color = (
                    min(255, max(0, color[0] + random.randint(-30, 30))),
                    min(255, max(0, color[1] + random.randint(-30, 30))),
                    min(255, max(0, color[2] + random.randint(-30, 30)))
                )
                pixels[x, y] = noise_color
        
        # Save with moderate quality to control file size
        image.save(filepath, format="JPEG", quality=75)
        
    except Exception as e:
        print(f"Warning: Failed to create image {filepath}: {e}")
        # Create a minimal fallback image
        fallback_image = Image.new('RGB', (100, 100), (128, 128, 128))
        fallback_image.save(filepath, format="JPEG", quality=75)


def estimate_content_size(paragraphs: int, tables: int) -> int:
    """Estimate the XML size based on content elements."""
    # Rough estimates based on XML structure
    paragraph_size = PARAGRAPH_TEXT_SIZE + 50  # Text + XML overhead
    table_size = TABLE_ROWS * TABLE_COLS * 20 + 200  # Table structure overhead
    
    return paragraphs * paragraph_size + tables * table_size


def create_topic(topic_id: str, title: str, image_filename: str, 
                conref_targets: Optional[List[Dict[str, str]]] = None, 
                xref_target: Optional[str] = None) -> Tuple[ET.Element, List[str]]:
    """Create a topic with unique IDs for paragraphs, conrefs, and xrefs."""
    topic_elem = ET.Element("topic", id=topic_id)
    
    title_elem = ET.SubElement(topic_elem, "title")
    title_elem.text = title
    
    body_elem = ET.SubElement(topic_elem, "body")
    paragraph_ids = []
    
    # Estimate how many elements we need to reach target size
    base_size = len(ET.tostring(topic_elem, encoding='utf-8'))
    remaining_size = TARGET_TOPIC_SIZE - base_size
    
    # Calculate approximate number of elements needed
    avg_paragraph_size = PARAGRAPH_TEXT_SIZE + 50
    avg_table_size = TABLE_ROWS * TABLE_COLS * 20 + 200
    avg_element_size = (avg_paragraph_size + avg_table_size) // 2
    
    estimated_elements = max(1, remaining_size // avg_element_size)
    
    # Create content elements
    for _ in range(estimated_elements):
        if random.choice([True, False]):
            # Create paragraph
            p_id = generate_random_id()
            p_elem = ET.SubElement(body_elem, "p", id=p_id)
            p_elem.text = generate_random_text(PARAGRAPH_TEXT_SIZE)
            paragraph_ids.append(p_id)
        else:
            # Create table
            table_elem = generate_random_table()
            body_elem.append(table_elem)
    
    # Add conrefs if applicable
    if conref_targets:
        for target in conref_targets:
            p_elem = ET.SubElement(body_elem, "p")
            p_elem.set("conref", f"{target['filename']}#{target['topic_id']}/{target['paragraph_id']}")
    
    # Add xref if applicable
    if xref_target:
        xref_p_elem = ET.SubElement(body_elem, "p")
        xref_elem = ET.SubElement(xref_p_elem, "xref", href=xref_target)
    
    # Add image reference
    image_elem = ET.SubElement(body_elem, "image", href=image_filename)
    
    return topic_elem, paragraph_ids


def write_xml_file(filepath: str, element: ET.Element, doctype: str) -> None:
    """Write XML element to file with proper formatting."""
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(XML_HEADER)
            f.write(doctype)
            f.write(ET.tostring(element, encoding="unicode"))
    except Exception as e:
        print(f"Error writing file {filepath}: {e}")


def create_map(map_id: str, map_index: int) -> str:
    """Create a map with topics and return the map filename."""
    map_elem = ET.Element("map")
    
    title_elem = ET.SubElement(map_elem, "title")
    title_elem.text = f"Map {map_index}"
    
    prev_paragraph_ids = []
    
    for i in range(1, TOPIC_NUMBER):
        topic_id = f"topic_{map_index}_{i}"
        
        # Create topicref
        topicref_elem = ET.SubElement(map_elem, "topicref", 
                                    href=f"{topic_id}.dita", 
                                    type="topic")
        
        topicref_title_elem = ET.SubElement(topicref_elem, "topicmeta")
        navtitle_elem = ET.SubElement(topicref_title_elem, "navtitle")
        navtitle_elem.text = f"Topic {map_index}_{i}"
        
        # Create image
        image_filename = f"image_{map_index}_{i}.jpg"
        create_random_image(os.path.join(OUTPUT_FOLDER, image_filename))
        
        # Prepare conref targets
        conref_targets = None
        if prev_paragraph_ids:
            conref_targets = [
                {
                    "filename": f"topic_{map_index}_{i - 1}.dita",
                    "topic_id": f"topic_{map_index}_{i - 1}",
                    "paragraph_id": pid
                } for pid in prev_paragraph_ids[:3]  # Limit to first 3 for performance
            ]
        
        # Prepare xref target
        xref_target = f"topic_{map_index}_{i + 1}.dita" if i < TOPIC_NUMBER - 1 else None
        
        # Create topic
        topic_elem, paragraph_ids = create_topic(
            topic_id, 
            f"Topic {map_index}_{i} Title", 
            image_filename,
            conref_targets, 
            xref_target
        )
        
        # Write topic file
        topic_filepath = os.path.join(OUTPUT_FOLDER, f"{topic_id}.dita")
        write_xml_file(topic_filepath, topic_elem, TOPIC_DOCTYPE)
        
        prev_paragraph_ids = paragraph_ids
    
    # Write map file
    map_filename = f"map_{map_index}.ditamap"
    map_filepath = os.path.join(OUTPUT_FOLDER, map_filename)
    write_xml_file(map_filepath, map_elem, MAP_DOCTYPE)
    
    return map_filename


def main() -> None:
    """Main function to generate the complete DITA structure."""
    try:
        # Create bookmap element
        bookmap_elem = ET.Element("bookmap")
        
        # Create maps
        for i in range(1, MAP_NUMBER + 1):  # Fixed off-by-one error
            map_filename = create_map(f"map_{i}", i)
            mapref_elem = ET.SubElement(bookmap_elem, "mapref", href=map_filename)
        
        # Write bookmap file
        bookmap_filepath = os.path.join(OUTPUT_FOLDER, "bookmap.ditamap")
        write_xml_file(bookmap_filepath, bookmap_elem, BOOKMAP_DOCTYPE)
        
        print(f"Successfully generated DITA files in: {OUTPUT_FOLDER}")
        print(f"Generated {MAP_NUMBER} maps with {TOPIC_NUMBER - 1} topics each")
        
    except Exception as e:
        print(f"Error in main execution: {e}")


if __name__ == "__main__":
    main()
