from xmlrpc.server import SimpleXMLRPCServer, SimpleXMLRPCRequestHandler
from socketserver import ThreadingMixIn
import xml.etree.ElementTree as ET
import threading
import os
import requests

XML_FILE = "notes.xml"
XML_LOCK = threading.Lock()


class RequestHandler(SimpleXMLRPCRequestHandler):
    rpc_paths = ("/RPC2",)


class ThreadedXMLRPCServer(ThreadingMixIn, SimpleXMLRPCServer):
    pass


def initialize_xml():
    """
    Create the XML file if it does not already exist.
    Structure:
    <notebook>
        <topic name="example">
            <note>
                <text>...</text>
                <timestamp>...</timestamp>
            </note>
        </topic>
    </notebook>
    """
    if not os.path.exists(XML_FILE):
        root = ET.Element("notebook")
        tree = ET.ElementTree(root)
        tree.write(XML_FILE, encoding="utf-8", xml_declaration=True)


def load_tree():
    initialize_xml()
    return ET.parse(XML_FILE)


def save_tree(tree):
    tree.write(XML_FILE, encoding="utf-8", xml_declaration=True)


def ping():
    return "Server is running."


def add_note(topic, text, timestamp):
    """
    Add a note to an existing topic or create a new topic if it does not exist.
    """
    if not isinstance(topic, str) or not topic.strip():
        return {"success": False, "message": "Topic cannot be empty."}

    if not isinstance(text, str) or not text.strip():
        return {"success": False, "message": "Text cannot be empty."}

    if not isinstance(timestamp, str) or not timestamp.strip():
        return {"success": False, "message": "Timestamp cannot be empty."}

    topic = topic.strip()
    text = text.strip()
    timestamp = timestamp.strip()

    with XML_LOCK:
        try:
            tree = load_tree()
            root = tree.getroot()

            topic_element = None
            for t in root.findall("topic"):
                if t.get("name", "").lower() == topic.lower():
                    topic_element = t
                    break

            if topic_element is None:
                topic_element = ET.SubElement(root, "topic")
                topic_element.set("name", topic)

            note_element = ET.SubElement(topic_element, "note")

            text_element = ET.SubElement(note_element, "text")
            text_element.text = text

            timestamp_element = ET.SubElement(note_element, "timestamp")
            timestamp_element.text = timestamp

            save_tree(tree)
            return {"success": True, "message": f"Note saved under topic '{topic}'."}

        except Exception as e:
            return {"success": False, "message": f"Error saving note: {str(e)}"}


def get_notes(topic):
    """
    Return all notes for a given topic.
    """
    if not isinstance(topic, str) or not topic.strip():
        return {"success": False, "message": "Topic cannot be empty.", "notes": []}

    topic = topic.strip()

    with XML_LOCK:
        try:
            tree = load_tree()
            root = tree.getroot()

            for t in root.findall("topic"):
                if t.get("name", "").lower() == topic.lower():
                    notes = []
                    for note in t.findall("note"):
                        text = note.findtext("text", default="")
                        timestamp = note.findtext("timestamp", default="")
                        notes.append({
                            "text": text,
                            "timestamp": timestamp
                        })

                    return {
                        "success": True,
                        "message": f"Found {len(notes)} note(s) under topic '{topic}'.",
                        "notes": notes
                    }

            return {"success": False, "message": f"Topic '{topic}' not found.", "notes": []}

        except Exception as e:
            return {"success": False, "message": f"Error reading notes: {str(e)}", "notes": []}


def get_all_topics():
    """
    Return a list of all topics in the XML database.
    """
    with XML_LOCK:
        try:
            tree = load_tree()
            root = tree.getroot()

            topics = [t.get("name", "") for t in root.findall("topic")]
            return {"success": True, "topics": topics}

        except Exception as e:
            return {"success": False, "topics": [], "message": str(e)}


def search_wikipedia(search_term):
    """
    Search Wikipedia using the OpenSearch API.
    At minimum, returns a link if found.
    """
    if not isinstance(search_term, str) or not search_term.strip():
        return {"success": False, "message": "Search term cannot be empty."}

    search_term = search_term.strip()

    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "opensearch",
        "search": search_term,
        "limit": 1,
        "namespace": 0,
        "format": "json"
    }

    headers = {
        "User-Agent": "RPCNotebookAssignment/1.0 (student project)"
    }

    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()

        titles = data[1] if len(data) > 1 else []
        descriptions = data[2] if len(data) > 2 else []
        links = data[3] if len(data) > 3 else []

        if not titles:
            return {
                "success": False,
                "message": f"No Wikipedia article found for '{search_term}'."
            }

        return {
            "success": True,
            "search_term": search_term,
            "title": titles[0],
            "description": descriptions[0] if descriptions else "",
            "link": links[0] if links else ""
        }

    except requests.RequestException as e:
        return {"success": False, "message": f"Wikipedia request failed: {str(e)}"}
    except Exception as e:
        return {"success": False, "message": f"Unexpected error: {str(e)}"}

def append_wikipedia_to_topic(topic, search_term):
    """
    Search Wikipedia and append the result to the given topic as a new note.
    """
    wiki_result = search_wikipedia(search_term)

    if not wiki_result.get("success"):
        return wiki_result

    wiki_text = (
        f"Wikipedia result for '{search_term}':\n"
        f"Title: {wiki_result.get('title', '')}\n"
        f"Description: {wiki_result.get('description', '')}\n"
        f"Link: {wiki_result.get('link', '')}"
    )

    timestamp = "Wikipedia API result"
    return add_note(topic, wiki_text, timestamp)


def main():
    initialize_xml()

    server = ThreadedXMLRPCServer(
        ("localhost", 8000),
        requestHandler=RequestHandler,
        allow_none=True
    )

    server.register_function(ping, "ping")
    server.register_function(add_note, "add_note")
    server.register_function(get_notes, "get_notes")
    server.register_function(get_all_topics, "get_all_topics")
    server.register_function(search_wikipedia, "search_wikipedia")
    server.register_function(append_wikipedia_to_topic, "append_wikipedia_to_topic")

    print("XML-RPC Notebook Server is running on localhost:8000...")
    print("Waiting for client requests...")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer shutting down...")
        server.server_close()


if __name__ == "__main__":
    main()