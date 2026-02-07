# Image Processing Module for Reveal.js Server
# Handles image path resolution, copying to temp directory, and markdown rewriting

import re
import shutil
import urllib.parse
from pathlib import Path


# Compiled regex patterns for image matching
PATTERNS = {
    'md_img': re.compile(r'!\[([^\]]*)\]\((?:<([^>]+)>|([^)\s]+))(?:\s+"[^"]*")?\)'),
    'html_img': re.compile(r'<img\s+[^>]*src=["\']([^"\']+)["\'][^>]*>'),
}

class ImageProcessor:
    """Processes images in markdown content for reveal.js presentations."""
    
    def __init__(self, md_file_path: str, temp_dir: str) -> None:
        self.md_dir = Path(md_file_path).parent.resolve()
        self.temp_dir = Path(temp_dir)
    
    def clear_temp_directory(self) -> None:
        """Remove all files from the temp directory."""
        for f in self.temp_dir.iterdir():
            if f.is_file():
                f.unlink()
    
    def resolve_image_path(self, img_path_decoded: str) -> Path | None:
        """
        Try to resolve the image path. Returns absolute path if found, None otherwise.
        Tries multiple strategies:
        1. If truly absolute and exists, use it
        2. Relative to markdown file directory
        3. If starts with /, strip the leading / and try relative to markdown dir
        """
        decoded_path = Path(img_path_decoded)
        
        # Strategy 1: Check if it's a real absolute path that exists
        if decoded_path.is_absolute() and decoded_path.exists():
            return decoded_path
        
        # Strategy 2: Relative to markdown file directory
        rel_path = (self.md_dir / img_path_decoded).resolve()
        if rel_path.exists():
            return rel_path
        
        # Strategy 3: If path starts with /, treat it as relative (strip leading /)
        if img_path_decoded.startswith('/'):
            stripped_path = img_path_decoded.lstrip('/')
            rel_path = (self.md_dir / stripped_path).resolve()
            if rel_path.exists():
                return rel_path
        
        return None
    
    def copy_to_temp(self, img_path: str) -> str | None:
        """Copy image to temp dir and return new path, or None if not found."""
        # Skip URLs and data URIs
        if img_path.startswith(('http://', 'https://', 'data:')):
            return None
        
        # Decode URL-encoded paths
        img_path_decoded = urllib.parse.unquote(img_path)
        
        abs_img_path = self.resolve_image_path(img_path_decoded)
        
        if abs_img_path:
            # Add hash of original path to handle same-named files in different dirs
            path_hash = str(hash(str(abs_img_path)))[-8:]
            name = abs_img_path.stem
            ext = abs_img_path.suffix
            unique_filename = f"{name}_{path_hash}{ext}"
            
            dest_path = self.temp_dir / unique_filename
            shutil.copy2(abs_img_path, dest_path)
            print(f"Copied image: {abs_img_path} -> {dest_path}")
            
            return f"/temp_images/{unique_filename}"
        else:
            print(f"Warning: Image not found: {img_path_decoded} (searched from {self.md_dir})")
            return None
    
    def _replace_md_img(self, match: re.Match) -> str:
        """Replace markdown image with temp path."""
        alt = match.group(1)
        # Group 2 is path in angle brackets <path>, Group 3 is path without brackets
        img_path = match.group(2) if match.group(2) else match.group(3)
        print(f"DEBUG: Matched image - alt='{alt}', path='{img_path}', groups={match.groups()}")
        
        new_path = self.copy_to_temp(img_path)
        if new_path:
            # URL-encode the path to handle spaces and special characters
            encoded_path = urllib.parse.quote(new_path)
            result = f"![{alt}]({encoded_path})"
            print(f"DEBUG: Replaced with: {result}")
            return result
        print(f"DEBUG: Image not found, keeping original: {match.group(0)}")
        return match.group(0)
    
    def _replace_html_img(self, match: re.Match) -> str:
        """Replace HTML img src with temp path."""
        full_match = match.group(0)
        img_path = match.group(1)
        
        new_path = self.copy_to_temp(img_path)
        if new_path:
            return full_match.replace(img_path, new_path)
        return full_match
    
    def process(self, md_content: str) -> str:
        """
        Find all image references in markdown, copy them to temp directory,
        and rewrite paths to point to /temp_images/
        """
        # Clear the temp directory for fresh images
        self.clear_temp_directory()
        
        # Apply all replacements
        md_content = PATTERNS['md_img'].sub(self._replace_md_img, md_content)
        md_content = PATTERNS['html_img'].sub(self._replace_html_img, md_content)
        
        return md_content
