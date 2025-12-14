import cv2
import numpy as np

def _convert_to_rgb(file):
    file.seek(0)
    file_bytes = np.asarray(bytearray(file.read()), dtype=np.uint8)
    img_bgr = cv2.imdecode(file_bytes, 1)
    return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
def _convert_to_bgr(file):
    file.seek(0)
    file_bytes = np.asarray(bytearray(file.read()), dtype=np.uint8)
    return cv2.imdecode(file_bytes, 1)
def cartoonize_image(img):
    img_bgr = _convert_to_bgr(img)
    img_color = cv2.edgePreservingFilter(img_bgr, flags=cv2.RECURS_FILTER, sigma_s=50, sigma_r=0.4)
    img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(img_gray, 70, 140) 
    kernel = np.ones((2,2), np.uint8)
    edges = cv2.dilate(edges, kernel, iterations=1) 
    edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    edges = cv2.bitwise_not(edges) 
    cartoon_img_bgr = cv2.bitwise_and(img_color, edges)
    return cv2.cvtColor(cartoon_img_bgr, cv2.COLOR_BGR2RGB)

def sketch_effect(img):
    img_rgb = _convert_to_rgb(img)
    img_gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    img_invert = cv2.bitwise_not(img_gray)
    img_blur = cv2.GaussianBlur(img_invert, (21, 21), 0)
    img_invert_blur = cv2.bitwise_not(img_blur)    
    sketch = cv2.divide(img_gray, img_invert_blur, scale=256.0)
    return cv2.cvtColor(sketch, cv2.COLOR_GRAY2RGB)

def pencil_color_effect(img):
    img_bgr = _convert_to_bgr(img)
    img_color = cv2.stylization(img_bgr, sigma_s=60, sigma_r=0.4) 
    img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    laplacian = cv2.Laplacian(img_gray, cv2.CV_64F, ksize=3) 
    laplacian = cv2.convertScaleAbs(laplacian)
    texture_layer = cv2.cvtColor(laplacian, cv2.COLOR_GRAY2BGR)
    final_pencil = cv2.addWeighted(img_color, 0.9, texture_layer, 0.25, 0)  
    return cv2.cvtColor(final_pencil, cv2.COLOR_BGR2RGB)

def anime_effect_simulation(img):
    img_bgr = _convert_to_bgr(img)
    Z = img_bgr.reshape((-1, 3))
    Z = np.float32(Z)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    K = 16 
    ret, label, center = cv2.kmeans(Z, K, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    center = np.uint8(center)
    res = center[label.flatten()]
    quantized_img_bgr = res.reshape(img_bgr.shape)   
    img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(img_gray, 90, 180) 
    edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    edges = cv2.bitwise_not(edges) 
    final_anime = cv2.bitwise_and(quantized_img_bgr, edges) 
    return cv2.cvtColor(final_anime, cv2.COLOR_BGR2RGB)

def watercolor_effect_simulation(img):
    img_bgr = _convert_to_bgr(img)
    img_diffused = img_bgr.copy()
    for _ in range(5):
        img_diffused = cv2.bilateralFilter(img_diffused, d=9, sigmaColor=35, sigmaSpace=35)
    img_stylized = cv2.stylization(img_diffused, sigma_s=80, sigma_r=0.2)
    final_watercolor = cv2.addWeighted(img_stylized, 0.8, img_bgr, 0.2, 0)
    final_watercolor = cv2.medianBlur(final_watercolor, 3) 
    return cv2.cvtColor(final_watercolor, cv2.COLOR_BGR2RGB)

def process_image_with_filter(uploaded_file, filter_name):
    uploaded_file.seek(0)
    if filter_name == "Classic Cartoon":
        return cartoonize_image(uploaded_file)
    elif filter_name == "Sketch Effect":
        return sketch_effect(uploaded_file)
    elif filter_name == "Pencil Color Effect":
        return pencil_color_effect(uploaded_file)
    elif filter_name == "Anime Simulation":
        return anime_effect_simulation(uploaded_file)
    elif filter_name == "Watercolor Simulation":
        return watercolor_effect_simulation(uploaded_file)
    else:
        return _convert_to_rgb(uploaded_file)
