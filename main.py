import requests
from bs4 import BeautifulSoup
import csv
from concurrent.futures import ThreadPoolExecutor
import os
import pandas as pd

# Initialize global data storage
data = {}
all_heads = []

def scrap(part_number):
    global data, all_heads
    print(part_number)
    
    # URL with the part number interpolated
    url = f"https://www.acurapartswarehouse.com/oem/acura~seal~power~steering~pump~{part_number}.html"

    # Cookies and Headers
    cookies = {
        'GuidNew': 'c78442b2-fe34-428c-8f67-ab3c1a018e27',
        '_gid': 'GA1.2.2026941889.1724052094',
        'CartTotal': '0',
        '_gat_gtag_UA_10801806_1': '1',
        '_ga_HCCE254Q4E': 'GS1.1.1724052094.1.1.1724053232.0.0.0',
        '_ga': 'GA1.1.397633598.1724052094',
        '_ga_9QHH6WSPCQ': 'GS1.1.1724052094.1.1.1724053241.0.0.0',
    }

    headers = {
        'Accept': '*/*',
        'Accept-Language': 'en-GB,en-US;q=0.9,en;q=0.8',
        'Connection': 'keep-alive',
        'Content-Type': 'application/json',
        'Referer': 'https://www.acurapartswarehouse.com/',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36',
        'accessToken': '',
        'currentHost': 'www.acurapartswarehouse.com',
        'currentUrl': 'https://www.acurapartswarehouse.com/',
        'guid': 'c78442b2-fe34-428c-8f67-ab3c1a018e27',
        'logkey': '172405325858125.777915983121204',
        'sec-ch-ua': '"Not)A;Brand";v="99", "Google Chrome";v="127", "Chromium";v="127"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'site': 'APW',
    }

    # Sending the GET request
    response = requests.get(url, cookies=cookies, headers=headers)
    soup = BeautifulSoup(response.content, 'lxml')
    
    # Extracting title and description
    try:
        p_header = soup.find("div", {'class': 'acc-part-number-wrap'})
        if p_header:
            try:
                title = p_header.find("h1").text.strip() if p_header.find("h1") else ''
            except:
                title = ''
                print("No title found")

            try:
                desc = soup.find("div",{"class":"html-show-more-content"}).text.strip() if p_header.find("p") else ""            
            except:
                desc = ''
                print("No description found")
        else:
            p_header = soup.find("div", {'class': 'part-number-wrap'})
            try:
                title = p_header.find("h1").text.strip() if p_header.find("h1") else ''
            except:
                title = ''
                print("No title found")

            try:
                desc = p_header.find("p").text.strip() if p_header.find("p") else ''
            except:
                desc = ''
                print("No description found")
    except:
        print("no pheader found")
    
    # Initialize part-specific data
    part_data = {
        'Part Number': part_number,
        'Part URL': url,
        'Title': title,
        'Description_1': desc
    }

    # Extract heads and bodies
    try:
        part_details = soup.find('ul', class_='pn-detail-list').find_all("li")
        for li in part_details:
            head = li.find("span").text.strip()
            body = li.find("div").text.strip()
            part_data[head] = body
    except:
        print("no more data")

    # Extract images
    try:
        imagelink = soup.find("div", {'class': 'ab-carousel-list'}).find_all("picture")
        for index, picture in enumerate(imagelink):
            img_tag = picture.find("img")
            if img_tag:
                img_src = img_tag["src"]
                img_url = f"https://www.acurapartswarehouse.com{img_src}"
                img_extension = os.path.splitext(img_src)[1]  # Extract the image extension
                img_filename = f"{part_number}_{index + 1}{img_extension}"
                part_data[f'image_link_{index + 1}'] = img_url
                part_data[f'image_{index + 1}'] = img_filename
    except:
        try:
            imagelink = soup.find("div", {'class': 'pn-img pn-detail-img-area pn-img-o-img'}).find_all("picture")
            for index, picture in enumerate(imagelink):
                img_tag = picture.find("img")
                if img_tag:
                    img_src = img_tag["src"]
                    img_url = f"https://www.acurapartswarehouse.com{img_src}"
                    img_extension = os.path.splitext(img_src)[1]  # Extract the image extension
                    img_filename = f"{part_number}_{index + 1}{img_extension}"
                    part_data[f'image_link_{index + 1}'] = img_url
                    part_data[f'image_{index + 1}'] = img_filename
        except:
            print("No images found")

    # Store part-specific data
    if all(value == '' for value in part_data.values()):
        # Log the part number into a missed_them.csv file if no data was found
        with open("missed_them.csv", 'a', newline='', encoding='utf-8') as missed_file:
            writer = csv.writer(missed_file)
            writer.writerow([part_number])
    else:
        # Store valid data
        data[part_number] = part_data
        for key in part_data:
            if key not in all_heads:
                all_heads.append(key)
                with open("final_missrerun4.txt", "w", encoding='utf-8') as file:
                    file.write(str(all_heads))
        list_data = [part_data.get(head, "") for head in all_heads]
        with open("final_missrerun4.csv", 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(list_data)

# Load the parts from an Excel file
parts = pd.read_csv("missing_in_csv3.csv").iloc[:, 0].tolist()

# Use ThreadPoolExecutor for concurrent requests
with ThreadPoolExecutor(max_workers=20) as executor:
    executor.map(scrap, parts)

