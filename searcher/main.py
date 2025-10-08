import os
import sys
import json
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route("/search", methods=["POST"])
def retrive_user_input():
    data = request.json
    search_term = data.get("search_term", "")
    if not search_term:
        return jsonify({"error": "No search term provided"}), 400
    
    links = search_link(search_term)
    print(f"Search term: {search_term}, Links found: {links}")
    if links:
        return jsonify({"links": links}), 200
    else:
        return jsonify({"message": "No links found"}), 404

def search_link(search_term):
    search_term = search_term.lower()
    search_term = search_term.replace(" ", "_")
    url_counts = {}  # Dictionary to store URL:count pairs
    
    if not os.path.exists("data.json"):
        return None
        
    try:
        with open("data.json", "r") as file:
            data = json.load(file)
            word_list = data.get("wordList", [])
            
            for item in word_list:
                for word, word_data in item.items():
                    if search_term in word.lower():
                        if "urls" in word_data:
                            urls = word_data["urls"]
                            for url, count in urls.items():
                                if url in url_counts:
                                    url_counts[url] += count
                                else:
                                    url_counts[url] = count
        
        # Sort URLs by count in descending order
        sorted_urls = sorted(url_counts.items(), key=lambda x: x[1], reverse=True)
        return [url for url, count in sorted_urls]
                        
    except json.JSONDecodeError:
        print("Error: Invalid JSON file")
        return None
    except Exception as e:
        print(f"Error reading file: {str(e)}")
        return None

if __name__ == "__main__":
    app.run(debug=True)