import math
import struct

class Point:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)

    def __repr__(self):
        return f"({self.x:.2f}, {self.y:.2f})"

class Canvas:
    def __init__(self, width, height, bg_color=(0, 0, 0)):
        self.width = width
        self.height = height
        self.pixels = [bg_color] * (width * height)

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            idx = int(y) * self.width + int(x)
            self.pixels[idx] = color

    def save_ppm(self, filename):
        """Сохранение в ппм"""
        with open(filename, 'w') as f:
            f.write(f"P3\n{self.width} {self.height}\n255\n")
            for i, color in enumerate(self.pixels):
                f.write(f"{color[0]} {color[1]} {color[2]} ")
                if (i + 1) % self.width == 0:
                    f.write("\n")
        print(f"Файл {filename} сохранен.")

    def save_bmp(self, filename):
        """Сохранение в формат BMP"""
        w, h = self.width, self.height
        padding = (4 - (w * 3) % 4) % 4
        file_size = 14 + 40 + (3 * w + padding) * h
        bf_type = b'BM'
        bf_off_bits = 54  # 14 + 40
        bi_size = 40
        bi_planes = 1
        bi_bit_count = 24
        bi_compression = 0
        
        with open(filename, 'wb') as f:
            f.write(bf_type)
            f.write(struct.pack('<I', file_size))
            f.write(struct.pack('<H', 0)) 
            f.write(struct.pack('<H', 0))
            f.write(struct.pack('<I', bf_off_bits))
            
            f.write(struct.pack('<I', bi_size))
            f.write(struct.pack('<i', w))
            f.write(struct.pack('<i', -h)) 
            f.write(struct.pack('<H', bi_planes))
            f.write(struct.pack('<H', bi_bit_count))
            f.write(struct.pack('<I', bi_compression))
            f.write(struct.pack('<I', 0)) 
            f.write(struct.pack('<i', 0)) 
            f.write(struct.pack('<i', 0)) 
            f.write(struct.pack('<I', 0)) 
            f.write(struct.pack('<I', 0)) 
            for y in range(h):
                row_start = y * w
                for x in range(w):
                    r, g, b = self.pixels[row_start + x]
                    f.write(struct.pack('BBB', b, g, r))
                f.write(b'\x00' * padding)
        print(f"Файл {filename} сохранен.")

def cross_product_z(a, b, c):
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)

def intersect(p1, p2, cp1, cp2):
    det = (p1.x - p2.x) * (cp1.y - cp2.y) - (p1.y - p2.y) * (cp1.x - cp2.x)
    
    if det == 0:
        return None 
    
    t = ((p1.x - cp1.x) * (cp1.y - cp2.y) - (p1.y - cp1.y) * (cp1.x - cp2.x)) / det
    
    x = p1.x + t * (p2.x - p1.x)
    y = p1.y + t * (p2.y - p1.y)
    return Point(x, y)

def is_inside(p, cp1, cp2):
    return cross_product_z(cp1, cp2, p) >= 0 

def sutherland_hodgman_clip(subject_polygon, clipper_polygon):
    output_list = subject_polygon
    for i in range(len(clipper_polygon)):
        input_list = output_list
        output_list = []
        
        if not input_list:
            break

        cp1 = clipper_polygon[i - 1]
        cp2 = clipper_polygon[i]

        for j in range(len(input_list)):
            curr_point = input_list[j]
            prev_point = input_list[j - 1]

            curr_in = is_inside(curr_point, cp1, cp2)
            prev_in = is_inside(prev_point, cp1, cp2)

            if curr_in:
                if not prev_in:
                    inters = intersect(prev_point, curr_point, cp1, cp2)
                    if inters: output_list.append(inters)
                output_list.append(curr_point)
            elif prev_in:
                inters = intersect(prev_point, curr_point, cp1, cp2)
                if inters: output_list.append(inters)
                
    return output_list

def bresenham_line(canvas, p1, p2, color):
    x1, y1 = int(p1.x), int(p1.y)
    x2, y2 = int(p2.x), int(p2.y)
    
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy
    
    while True:
        canvas.set_pixel(x1, y1, color)
        if x1 == x2 and y1 == y2:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x1 += sx
        if e2 < dx:
            err += dx
            y1 += sy

def scanline_fill(canvas, polygon, color):
    if not polygon:
        return

    min_y = int(min(p.y for p in polygon))
    max_y = int(max(p.y for p in polygon))
    min_y = max(0, min_y)
    max_y = min(canvas.height - 1, max_y)

    n = len(polygon)

    for y in range(min_y, max_y + 1):
        intersections = []
        for i in range(n):
            p1 = polygon[i]
            p2 = polygon[(i + 1) % n]

            if int(p1.y) == int(p2.y):
                continue
            if min(p1.y, p2.y) < y <= max(p1.y, p2.y):
                x = p1.x + (y - p1.y) * (p2.x - p1.x) / (p2.y - p1.y)
                intersections.append(x)
        intersections.sort()
        for i in range(0, len(intersections), 2):
            if i + 1 < len(intersections):
                x_start = int(intersections[i])
                x_end = int(intersections[i+1])
                x_start = max(0, x_start)
                x_end = min(canvas.width - 1, x_end)
                
                for x in range(x_start, x_end + 1):
                    canvas.set_pixel(x, y, color)

def main():
    # Размеры изображения
    W, H = 800, 600
    canvas = Canvas(W, H, bg_color=(30, 30, 30)) # Темно-серый фон

    poly_points = [
        Point(100, 100), Point(200, 50), Point(300, 100), 
        Point(300, 300), Point(250, 400), Point(150, 400), 
        Point(100, 300), Point(50, 200)
    ]

    poly_points = [
        Point(100, 100), Point(400, 50), Point(600, 300), 
        Point(400, 500), Point(100, 400), Point(200, 250)
    ]

    clipper_points = [
        Point(170, 170),
        Point(470, 170),
        Point(470, 470),
        Point(170, 470)
    ]

    clipped_poly = sutherland_hodgman_clip(poly_points, clipper_points)

    print(f"Вершин исходного полигона: {len(poly_points)}")
    print(f"Вершин после отсечения: {len(clipped_poly)}")
    for p in clipped_poly:
        print(p)

    fill_color = (0, 255, 100)
    scanline_fill(canvas, clipped_poly, fill_color)
    window_color = (255, 255, 255)
    for i in range(len(clipper_points)):
        p1 = clipper_points[i]
        p2 = clipper_points[(i + 1) % len(clipper_points)]
        bresenham_line(canvas, p1, p2, window_color)
    src_color = (255, 50, 50)
    for i in range(len(poly_points)):
        p1 = poly_points[i]
        p2 = poly_points[(i + 1) % len(poly_points)]
        bresenham_line(canvas, p1, p2, src_color)
    res_border_color = (255, 255, 0)
    for i in range(len(clipped_poly)):
        p1 = clipped_poly[i]
        p2 = clipped_poly[(i + 1) % len(clipped_poly)]
        bresenham_line(canvas, p1, p2, res_border_color)
    canvas.save_ppm("output_variant12.ppm")
    canvas.save_bmp("output_variant12.bmp")

if __name__ == "__main__":
    main()