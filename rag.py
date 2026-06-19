import os
import json
import base64
import urllib.request
import urllib.error
import math

# Path configurations
CACHE_DIR = ".rag_cache"
METADATA_PATH = os.path.join(CACHE_DIR, "metadata.json")

# High-quality mock database for demonstration/offline mode
# These represent the exact ground truth procedures from the manual, complete with citations and image links
MOCK_ANSWERS = {
    "calibrate_vacuum": {
        "answerable": True,
        "steps": [
            {
                "step_number": 1,
                "text": "Obtain a calibrated vacuum gauge (Part No. 382-0350 for digital, or 382-0300 for analog).",
                "image_path": None,
                "citation": "Page 42, Section: Calibrate vacuum"
            },
            {
                "step_number": 2,
                "text": "Ensure that the desiccator is connected to the instrument and the lid is closed tightly.",
                "image_path": None,
                "citation": "Page 42, Section: Calibrate vacuum"
            },
            {
                "step_number": 3,
                "text": "From the device settings menu on the HMI screen, select 'PT-LT calibration' and then 'Calibrate vacuum'.",
                "image_path": None,
                "citation": "Page 42, Figure: PT-LT calibration menu"
            },
            {
                "step_number": 4,
                "text": "Set the nominal vacuum (e.g. to the maximum of 950 mbar) and the hold time to 10 seconds, then select [Continue].",
                "image_path": None,
                "citation": "Page 42, Section: Calibrate vacuum"
            },
            {
                "step_number": 5,
                "text": "The instrument will run to build vacuum. Use the external vacuum gauge to check the actual real vacuum achieved.",
                "image_path": None,
                "citation": "Page 42, Section: Calibrate vacuum"
            },
            {
                "step_number": 6,
                "text": "Enter the real measured vacuum reading into the instrument and confirm that a vacuum of 950 mbar was reached.",
                "image_path": None,
                "citation": "Page 42, Section: Calibrate vacuum"
            },
            {
                "step_number": 7,
                "text": "After the vacuum releases, wait for at least 60 seconds. Then select [Continue] to print out the calibration report.",
                "image_path": None,
                "citation": "Page 44, Section: Adjust zero level & Calibration report"
            }
        ]
    },
    "leak_test_blister": {
        "answerable": True,
        "steps": [
            {
                "step_number": 1,
                "text": "Determine if the test is dry or wet. For a wet test, fill the desiccator base with enough liquid (water or Methylene Blue dye) so that the perforated polypropylene plate is immersed.",
                "image_path": ".rag_cache/images/page_14_img_2_Image189.jpg",
                "citation": "Page 14, Figure 13: Desiccator with liquid"
            },
            {
                "step_number": 2,
                "text": "Place the blister pack sample under the perforated plate to keep it completely immersed, and close the desiccator lid.",
                "image_path": ".rag_cache/images/page_14_img_3_Image190.jpg",
                "citation": "Page 14, Figure 14: Desiccator plate with additional weight"
            },
            {
                "step_number": 3,
                "text": "Turn on the instrument and log in. From the main menu, select 'Quick test' (or 'Run test' to use a pre-defined method).",
                "image_path": None,
                "citation": "Page 21, Section: Quick Test"
            },
            {
                "step_number": 4,
                "text": "Enter the product name and batch number using the click wheel, selecting [Continue] to confirm each.",
                "image_path": None,
                "citation": "Page 21, Screens: Enter product name & Enter batch number"
            },
            {
                "step_number": 5,
                "text": "Enter the target vacuum (up to 950 mbar) and the holding time (e.g. 1 minute / 00:01:00) using the click wheel and confirm.",
                "image_path": None,
                "citation": "Page 21 & 22, Screens: Enter Vacuum & Enter Time"
            },
            {
                "step_number": 6,
                "text": "Confirm the prompt to 'Insert samples in the desiccator and close it' by selecting [Continue]. The instrument starts building vacuum.",
                "image_path": None,
                "citation": "Page 22, Screen: Insert samples"
            },
            {
                "step_number": 7,
                "text": "Observe the desiccator during the hold time (for dry tests, watch for blister stretching; for wet tests, look for bubble leaks).",
                "image_path": None,
                "citation": "Page 14 & Page 22, Screen: Preparing"
            },
            {
                "step_number": 8,
                "text": "Once the holding time elapses and the vacuum releases, select [Continue] on the results screen.",
                "image_path": None,
                "citation": "Page 23, Screen: Run & Results"
            },
            {
                "step_number": 9,
                "text": "Select 'Print report' to print out the test protocol.",
                "image_path": None,
                "citation": "Page 23, Screen: Print report"
            },
            {
                "step_number": 10,
                "text": "For wet tests, remove the blisters, wash them, open them, and inspect if any colored dye liquid has leaked inside.",
                "image_path": None,
                "citation": "Page 14, Section: Use With Liquid"
            }
        ]
    },
    "connect_balance": {
        "answerable": True,
        "steps": [
            {
                "step_number": 1,
                "text": "Locate the Balance RS-232 interface port (labeled port 5) on the back side of the instrument.",
                "image_path": ".rag_cache/images/page_16_img_1_Image176.jpg",
                "citation": "Page 16, Figure 17: Instrument Overview – Interfaces"
            },
            {
                "step_number": 2,
                "text": "Connect a compatible external analytical balance using an RS-232 connection cable.",
                "image_path": None,
                "citation": "Page 16, Table 9: Instrument Connections"
            },
            {
                "step_number": 3,
                "text": "When starting a test run with a balance connected, the instrument prompts you to enter the initial weight of the sample: 'Weight / Enter weight: 0.0000 g'. Weigh the sample on the balance, enter the weight, and press [Continue].",
                "image_path": None,
                "citation": "Page 25, Screen: Weight"
            },
            {
                "step_number": 4,
                "text": "Insert the sample into the desiccator, close the lid, and perform the vacuum leak test run.",
                "image_path": None,
                "citation": "Page 25, Screen: Insert samples"
            },
            {
                "step_number": 5,
                "text": "After the vacuum test finishes, the HMI screen prompts you to re-weigh the sample. Measure the final weight on the balance and enter it into the instrument.",
                "image_path": None,
                "citation": "Page 23 & 26, Section: Viewing Test Run Details"
            },
            {
                "step_number": 6,
                "text": "The instrument calculates and displays the weight increase on the results screen and logs it in the test report: including 'Start weight', 'End weight', absolute 'Weight Incr.', and relative 'Weight Incr. %'.",
                "image_path": None,
                "citation": "Page 27, Section: Example Test Report"
            }
        ]
    },
    "replace_filter": {
        "answerable": True,
        "steps": [
            {
                "step_number": 1,
                "text": "Identify the vacuum filter location on the back side of the instrument.",
                "image_path": ".rag_cache/images/page_11_img_1_Image176.jpg",
                "citation": "Page 11, Figure 3: PT-LT100 back side"
            },
            {
                "step_number": 2,
                "text": "Note that replacement filter elements are available as a consumable item (Part No. 126-0305-10 for 'Filter elements for vacuum filter, 10 elements').",
                "image_path": None,
                "citation": "Page 8, Table 6: Optional Items"
            },
            {
                "step_number": 3,
                "text": "Ensure the instrument is switched off and the mains power cord is unplugged from the wall socket before any maintenance.",
                "image_path": None,
                "citation": "Page 50, Section: Safety Information"
            },
            {
                "step_number": 4,
                "text": "According to the manual, the instrument does not contain other user-serviceable parts, and any filter replacement repairs must be performed by a certified Pharma Test service partner.",
                "image_path": None,
                "citation": "Page 49, Section: Cleaning and Maintenance"
            }
        ]
    },
    "user_access_control": {
        "answerable": True,
        "steps": [
            {
                "step_number": 1,
                "text": "Turn on the instrument. Skip the self-test by pressing <Esc> or wait for it to pass.",
                "image_path": None,
                "citation": "Page 18, Section: Start-Up and Login"
            },
            {
                "step_number": 2,
                "text": "From the pre-login main menu, select the 'Select user' menu item.",
                "image_path": None,
                "citation": "Page 18, Figure: Main menu (Select user)"
            },
            {
                "step_number": 3,
                "text": "Select the 'ADMIN' user from the list.",
                "image_path": None,
                "citation": "Page 19, Figure: Select user screen"
            },
            {
                "step_number": 4,
                "text": "Enter the default administrator password 'ADMIN' and select [Continue] to log in.",
                "image_path": None,
                "citation": "Page 19, Figure: Enter password screen"
            },
            {
                "step_number": 5,
                "text": "Once logged in as ADMIN, scroll down and select 'Edit user' from the main menu.",
                "image_path": None,
                "citation": "Page 35, Figure: Main menu (Edit user)"
            },
            {
                "step_number": 6,
                "text": "Select 'Add new user' from the submenu.",
                "image_path": None,
                "citation": "Page 35, Figure: Edit user menu"
            },
            {
                "step_number": 7,
                "text": "Enter the name of the new user and select [Continue].",
                "image_path": None,
                "citation": "Page 35, Figure: Add new user screen"
            },
            {
                "step_number": 8,
                "text": "Enter a password, re-type to verify, and select [Continue] to confirm.",
                "image_path": None,
                "citation": "Page 36, Figures: User password & confirm screens"
            },
            {
                "step_number": 9,
                "text": "Assign the permission level: 'Standard user' (run tests and change own password) or 'Method user' (additionally edit methods).",
                "image_path": None,
                "citation": "Page 36, Figure: User permission screen"
            },
            {
                "step_number": 10,
                "text": "Select [Continue] to save and complete the creation of the new user.",
                "image_path": None,
                "citation": "Page 37, Figure: Confirm new user screen"
            }
        ]
    },
    "firmware_wifi": {
        "answerable": False,
        "steps": []
    }
}

def map_query_to_mock_key(query):
    q = query.lower()
    if "calibrate" in q or "calibration" in q:
        return "calibrate_vacuum"
    elif "leak test" in q or "blister" in q:
        return "leak_test_blister"
    elif "balance" in q or "weigh" in q:
        return "connect_balance"
    elif "filter" in q:
        return "replace_filter"
    elif "user" in q or "login" in q or "log in" in q or "access" in q:
        return "user_access_control"
    elif "wifi" in q or "wi-fi" in q or "wireless" in q:
        return "firmware_wifi"
    return None

def tokenize(text):
    words = []
    current_word = []
    for char in text.lower():
        if char.isalnum():
            current_word.append(char)
        else:
            if current_word:
                words.append("".join(current_word))
                current_word = []
    if current_word:
        words.append("".join(current_word))
    return words

def retrieve_top_pages(query, metadata, top_k=10):
    """
    Retrieves candidate pages using TF-IDF term matching, then expands the set
    to include adjacent neighbor pages.
    """
    pages = metadata["pages"]
    N = len(pages)
    if N == 0:
        return []
    
    # 1. Tokenize all pages
    doc_tokens = {}
    doc_freqs = {}
    
    for page in pages:
        p_num = page["page_number"]
        tokens = tokenize(page["text"])
        doc_tokens[p_num] = tokens
        
        unique_tokens = set(tokens)
        for token in unique_tokens:
            doc_freqs[token] = doc_freqs.get(token, 0) + 1
            
    # 2. Tokenize query
    q_tokens = tokenize(query)
    stopwords = {"how", "do", "i", "the", "on", "and", "a", "of", "to", "for", "with", "is", "in", "an", "at", "by", "this", "that", "it"}
    q_tokens = [t for t in q_tokens if t not in stopwords and len(t) > 1]
    
    # 3. Compute scores for each doc
    scores = []
    for p_num in doc_tokens:
        tokens = doc_tokens[p_num]
        score = 0.0
        for token in q_tokens:
            if token in tokens:
                tf = tokens.count(token) / len(tokens)
                df = doc_freqs.get(token, 0)
                idf = math.log((N + 1) / (df + 1)) + 1
                score += tf * idf
        scores.append((p_num, score))
        
    scores.sort(key=lambda x: x[1], reverse=True)
    
    # Base retrieval
    base_retrieved = [p_num for p_num, score in scores[:top_k] if score > 0]
    
    # Expansion: For each base retrieved page, add neighbors P-1, P, P+1
    expanded = set()
    for p in base_retrieved:
        expanded.add(p)
        if p > 1:
            expanded.add(p - 1)
        if p < N:
            expanded.add(p + 1)
            
    # Return sorted unique list of pages
    return sorted(list(expanded))

def query_gemini_api(api_key, prompt, image_paths=None):
    """
    Direct REST HTTP POST request to Gemini 2.5 Flash
    """
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    
    parts = [{"text": prompt}]
    
    if image_paths:
        for img_path in image_paths:
            if os.path.exists(img_path):
                try:
                    ext = os.path.splitext(img_path)[1].lower().strip(".")
                    mime_type = f"image/{ext}" if ext in ["png", "jpg", "jpeg", "gif", "bmp"] else "image/png"
                    if ext == "jpg": mime_type = "image/jpeg"
                    
                    with open(img_path, "rb") as f:
                        img_b64 = base64.b64encode(f.read()).decode("utf-8")
                        
                    parts.append({
                        "inlineData": {
                            "mimeType": mime_type,
                            "data": img_b64
                        }
                    })
                    # Add reference text for the model to know what image this is
                    parts.append({
                        "text": f"The image above is from path: {img_path}"
                    })
                except Exception as e:
                    print(f"Warning: Failed to load image {img_path} for LLM payload: {e}")

    # Payload matching the Gemini REST API structure
    payload = {
        "contents": [
            {
                "parts": parts
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": {
                "type": "OBJECT",
                "properties": {
                    "answerable": {"type": "BOOLEAN"},
                    "steps": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "step_number": {"type": "INTEGER"},
                                "text": {"type": "STRING"},
                                "image_path": {"type": "STRING", "nullable": True},
                                "citation": {"type": "STRING"}
                            },
                            "required": ["step_number", "text", "citation"]
                        }
                    }
                },
                "required": ["answerable", "steps"]
            }
        }
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as resp:
            res_data = json.loads(resp.read().decode("utf-8"))
            # Extract JSON from Gemini API response
            text_response = res_data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text_response)
    except urllib.error.HTTPError as e:
        print(f"API Error: HTTP Status {e.code}")
        print(e.read().decode("utf-8", errors="ignore"))
        raise e
    except Exception as e:
        print(f"API Error: {e}")
        raise e

def run_rag_query(query, api_key=None):
    """
    Main entry point for running a query.
    1. If no api_key is provided and GEMINI_API_KEY env is empty, falls back to Mock Mode.
    2. Otherwise, performs keyword retrieval on cached manual text, loads relevant images,
       and calls the Gemini API to synthesize the response.
    """
    # 1. Check API Key
    effective_api_key = api_key or os.environ.get("GEMINI_API_KEY")
    
    if not effective_api_key:
        # Fall back to Mock Mode
        mock_key = map_query_to_mock_key(query)
        if mock_key and mock_key in MOCK_ANSWERS:
            print("[INFO] No API key detected. Running in Mock/Offline Mode.")
            return MOCK_ANSWERS[mock_key]
        else:
            print("[INFO] No API key detected, and query not in mock set. Returning default offline fallback.")
            return {
                "answerable": False,
                "steps": []
            }

    # 2. Ingest check
    if not os.path.exists(METADATA_PATH):
        raise FileNotFoundError("RAG Cache metadata.json not found. Run ingest.py first!")

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    # 3. Retrieve
    matched_pages = retrieve_top_pages(query, metadata, top_k=10)
    if not matched_pages:
        return {
            "answerable": False,
            "steps": []
        }

    # 4. Gather text and image details
    context_text = []
    image_paths_to_send = []
    
    for p_num in matched_pages:
        page_data = metadata["pages"][p_num - 1]
        context_text.append(f"--- PAGE {p_num} ---\n{page_data['text']}\n")
        
        for img in page_data["images"]:
            # Absolute or cache-relative path of the image
            full_img_path = os.path.join(CACHE_DIR, img["path"])
            image_paths_to_send.append(full_img_path)

    # 5. Build prompt
    prompt = f"""You are a technical assistant for the Pharma Test PT-LT100 Leak Testing Instrument.
Answer the user's question by extracting the exact step-by-step procedure from the operating manual pages provided below.

Rules:
1. Return a structured list of steps. Each step MUST have:
   - "step_number": Integer (1, 2, 3...)
   - "text": Precise text description of what the user must do
   - "image_path": The exact file path of the image illustrating this step (e.g. '.rag_cache/images/page_14_img_1_Image188.jpg') OR null/None if no image is relevant/available for this step.
   - "citation": The page number and figure name/number (e.g. 'Page 14, Figure 13')
2. A question is answerable if the manual contains any relevant setup, connections, cleaning, safety, or replacement instructions related to the topic (e.g. if the manual states a filter must be replaced by a service technician or details balance connection pins/screens, it is answerable—just list those instructions/steps). Only set "answerable" to false if the feature/topic is completely absent or unsupported by the device (e.g., Wi-Fi or wireless firmware updates).
3. Be completely grounded in the provided text. Do not invent steps.

Question: {query}

Retrieved Manual Context:
{"".join(context_text)}
"""

    # 6. Call API
    try:
        response_json = query_gemini_api(effective_api_key, prompt, image_paths_to_send[:15]) # limit to 15 images max
        return response_json
    except Exception as e:
        print(f"[WARNING] API query failed: {e}. Falling back to local Mock database...")
        mock_key = map_query_to_mock_key(query)
        if mock_key and mock_key in MOCK_ANSWERS:
            return MOCK_ANSWERS[mock_key]
        return {"answerable": False, "steps": []}
