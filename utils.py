import cv2
import numpy as np
import os

def process_image(image_path):
  
    # 1. Read the image
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Could not read image")
    
    # 2. Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 3. CROP it to preserve microscopic details
    h, w = gray.shape
    crop_size = min(h, w, 512)
    start_y = h // 2 - crop_size // 2
    start_x = w // 2 - crop_size // 2
    gray = gray[start_y:start_y+crop_size, start_x:start_x+crop_size]
    
    # 4. Apply Fast Fourier Transform (FFT)
    f = np.fft.fft2(gray)
    fshift = np.fft.fftshift(f)
    
    # 5. Compute magnitude spectrum with log scaling 
    magnitude_spectrum = 20 * np.log(np.abs(fshift) + 1)
    magnitude_spectrum_vis = cv2.normalize(magnitude_spectrum, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    
    # Save the visual spectrum image to the static folder
    base_name = os.path.basename(image_path).rsplit('.', 1)[0]
    spectrum_filename = f"{base_name}_spectrum.png"
    spectrum_path = os.path.join('static', spectrum_filename)
    cv2.imwrite(spectrum_path, magnitude_spectrum_vis)
    
    # 6. --- IMPROVED MASKING LOGIC (The Crosshair) ---
    rows, cols = gray.shape
    crow, ccol = rows // 2, cols // 2
    
    
    # Create a mask of all 1s 
    analysis_mask = np.ones((rows, cols), np.uint8)
    
    
    # Mask out the low-frequency center (circle)
    cv2.circle(analysis_mask, (ccol, crow), 40, 0, -1) 
    
    # Mask out the horizontal and vertical axes to ignore text and borders
    axis_width = 4 
    analysis_mask[crow - axis_width:crow + axis_width, :] = 0  
    analysis_mask[:, ccol - axis_width:ccol + axis_width] = 0  
    
   
    # Get the raw magnitude values 
    mag = np.abs(fshift)
    
    # Extract only the high-frequency values that fall outside our masked zones
    high_freq_values = mag[analysis_mask == 1]
    
   
    mean_val = np.mean(high_freq_values)
    std_val = np.std(high_freq_values)
    
    # Get the absolute brightest spike and the median background level
    max_val = np.max(high_freq_values)
    median_val = np.median(high_freq_values)
    
   # PEAK RATIO CALCULATION (max/median) to quantify 
    peak_ratio = max_val / (median_val + 1e-5)
    

    print(f"File: {base_name} | Peak Ratio (max/median): {peak_ratio:.3f}")

    # 8.  DETECTION THRESHOLD 
   
    if peak_ratio < 65.0:  
        result_text = "Possible AI-generated (Unnatural frequency spike detected)"
    else:
        result_text = "Likely Real (Natural frequency distribution)"
    
   
    # Highlight the specific pixels that triggered the AI flag
    threshold_peak = mean_val + 3 * std_val 
    peaks = (mag > threshold_peak) & (analysis_mask == 1)
    
    highlight = np.zeros_like(gray)
    highlight[peaks] = 255
    peaks_filename = f"{base_name}_peaks.png"
    peaks_path = os.path.join('static', peaks_filename)
    cv2.imwrite(peaks_path, highlight)
    
    # 10. Return the data to app.py
    return {
        'spectrum': spectrum_filename,
        'peaks': peaks_filename, 
        'text': result_text
    }