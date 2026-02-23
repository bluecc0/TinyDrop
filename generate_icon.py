"""
Generate high-quality Windows icon file from PNG
Uses PNG embedding within ICO to preserve quality
"""
from PIL import Image
import io
import struct

def create_ico_with_png_embedding():
    """Create ICO file with embedded PNG for best quality"""
    try:
        # Load the PNG
        img = Image.open("icon.png")

        # Ensure RGBA mode
        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        # Create standard Windows icon sizes
        sizes = [16, 32, 48, 256]

        # ICO file header
        icon_dir_count = len(sizes)
        ico_header = struct.pack('<HHH', 0, 1, icon_dir_count)  # Reserved, Type (1=ICO), Count

        icon_entries = []
        image_data = b''
        data_offset = 6 + (16 * icon_dir_count)  # Header + all entries

        for size in sizes:
            # Resize image
            if size == 256:
                # For 256x256, embed the original PNG directly (Vista+ style)
                resized = img
            else:
                resized = img.resize((size, size), Image.Resampling.LANCZOS)

            # Save as PNG
            png_bytes = io.BytesIO()
            resized.save(png_bytes, format='PNG', optimize=True)
            png_data = png_bytes.getvalue()

            # Create icon directory entry
            width = size if size < 256 else 0  # 0 means 256 for ICO format
            height = size if size < 256 else 0

            entry = struct.pack('<BBBBHHII',
                width,           # Width
                height,          # Height
                0,               # Color count (0 for >8bpp)
                0,               # Reserved
                1,               # Color planes
                32,              # Bits per pixel
                len(png_data),   # Size of image data
                data_offset      # Offset to image data
            )

            icon_entries.append(entry)
            image_data += png_data
            data_offset += len(png_data)

        # Write ICO file
        with open("icon.ico", 'wb') as f:
            f.write(ico_header)
            f.write(b''.join(icon_entries))
            f.write(image_data)

        print(f"OK: Generated icon.ico with {len(sizes)} sizes (PNG embedded)")
        print(f"   Original: {img.size[0]}x{img.size[1]}")
        return True

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    import sys
    success = create_ico_with_png_embedding()
    sys.exit(0 if success else 1)
