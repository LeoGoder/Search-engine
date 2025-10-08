import requests
import time
import json
from bs4 import BeautifulSoup

def count_words(word_list):
    word_count = {}
    for word in word_list:
        if word in word_count:
            word_count[word] += 1
        else:
            word_count[word] = 1
    #print(word_count)
    return word_count

def extract_word(html_content):
    list_of_words = []
    list_of_ban_words = ['le', 'la', 'les', 'un', 'une', 'des', 'et', 'à', 'de', 'du', 'en', 'pour', 'dans', 'que', 'qui', 'sur', 'au', 'aux', 'ce', 'ces', 'se', 'ne', 'pas', 'plus', 'ou', 'par', 'avec', 'son', 'sa', 'ses', 'il', 'elle', 'ils', 'elles', 'nous', 'vous', 'mon', 'ton', 'son', 'ma', 'ta', 'sa']
    soup = BeautifulSoup(html_content, 'html.parser')
    word_find = soup.find_all('p')
    if word_find:
        for paragraphs in word_find:
                title_text = paragraphs.get_text()
                words = title_text.split()
                for word in words:
                    cleaned_word = word.strip('.,!?;:"\()[]{}').lower()
                    if cleaned_word and cleaned_word not in list_of_ban_words:
                        list_of_words.append(cleaned_word)
        #print(list_of_words)
        return list_of_words
    return None

def extract_links(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    links = []
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        if href.startswith('/wiki/') and not any(prefix in href for prefix in ['/wiki/Special:', '/wiki/Help:', '/wiki/Talk:']):
            full_url = f"https://fr.wikipedia.org{href}"
            links.append(full_url)
        if href.startswith('youtube.com') or href.startswith('http://youtube.com'):
            links.append(href)
    return links

def get_page_content(url):
    try:
        headers = {'User-Agent': 'MiniWikipediaCrawler/1.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"An error occurred: {e}")
        return None
    
if __name__ == "__main__":
    url = "https://fr.wikipedia.org/wiki/Formule_1"
    to_visit = [url]
    visited = set()

    # Initialize default data structure
    default_data = {
        "wordList": [
            {
                "Formule_1": {
                    "urls": {},
                    "count": 0
                }
            }
        ]
    }

    try:
        with open("data.json", "r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, FileNotFoundError):
        data = default_data
        with open("data.json", "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    while to_visit:
        current_url = to_visit.pop(0)
        content = get_page_content(current_url)
        if content:
            words = extract_word(content)
            if words:
                word_counts = count_words(words)
                for word, count in word_counts.items():
                    # Check if word exists in wordList
                    word_exists = False
                    for word_obj in data["wordList"]:
                        if word in word_obj:
                            word_obj[word]["urls"][current_url] = count
                            word_obj[word]["count"] += count
                            word_exists = True
                            break
                    
                    # If word doesn't exist, add it
                    if not word_exists:
                        data["wordList"].append({
                            word: {
                                "urls": {current_url: count},
                                "count": count
                            }
                        })

            links = extract_links(content)
            for link in links:
                if link not in visited and link not in to_visit:
                    to_visit.append(link)
            
            visited.add(current_url)
            
            # Save after processing each URL
            with open("data.json", "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)

            time.sleep(5)