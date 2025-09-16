import requests  
import os  
from urllib.parse import urlparse  
import hashlib  
from datetime import datetime  # For creating unique filenames with timestamps

def get_file_hash(file_path):
    # """A code for a file to check for duplicates."""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def is_image_content(headers):
    # """Check if the downloaded file is an image (either JPEG or PNG)."""
    content_type = headers.get('content-type', '').lower()
    return content_type.startswith('image/')

def fetch_and_save_image(url, output_dir="Fetched_Images"):
    # """Download an image from a URL, check it, and save it to a folder."""
    try:
        headers = {
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Making sure it's an image
        if not is_image_content(response.headers):
            print(f"✗ URL {url} does not point to an image")
            return False
            
        # Get the filename from the URL (e.g., 'image.jpg')
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        # If no filename, make one with the current time
        if not filename or not '.' in filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"image_{timestamp}.jpg"
        
        # Create the folder if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        # Combine folder and filename (e.g., 'Fetched_Images/image.jpg')
        filepath = os.path.join(output_dir, filename)
        
        # Make a unique code for the downloaded image
        content_hash = hashlib.sha256(response.content).hexdigest()
        # Check if the image is already in the folder
        for existing_file in os.listdir(output_dir):
            existing_path = os.path.join(output_dir, existing_file)
            if os.path.isfile(existing_path):
                if get_file_hash(existing_path) == content_hash:
                    print(f"✗ Duplicate image found for {url}: {existing_file}")
                    return False
        
        # Save the image to the folder in binary mode
        with open(filepath, 'wb') as f:
            f.write(response.content)
            
        # Print success messages
        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")
        return True
        
    except requests.exceptions.RequestException as e:
        # If there's a network problem (e.g., bad URL), show error
        print(f"✗ Connection error for {url}: {e}")
        return False
    except Exception as e:
        # If something else goes wrong, show error
        print(f"✗ An error occurred for {url}: {e}")
        return False

def main():
    # """Get URLs from the user and download images."""
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Ask for URLs (one per line, press Enter twice to finish)
    print("Enter image URLs (one per line, press Enter twice to finish, or enter one URL for single fetch):")
    urls = []
    while True:
        # Get one URL at a time
        url = input("Please enter the image URL: ").strip()
        if url:
            urls.append(url)
        if not url:
            break
    
    # If no URLs were given, exit
    if not urls:
        print("✗ No URLs provided. Exiting.")
        return
    
    # Download each image and count successes
    successful = 0
    for url in urls:
        if fetch_and_save_image(url):
            successful += 1
    
    # If only one URL, match the example output
    if len(urls) == 1:
        print("\nConnection strengthened. Community enriched.")
    else:
        # For multiple URLs, show a summary
        print(f"\nProcessed {len(urls)} URLs. {successful} images successfully fetched.")
        print("Connection strengthened. Community enriched.")

# Start the program
if __name__ == "__main__":
    main()
