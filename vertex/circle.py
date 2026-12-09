import cv2
import numpy as np
#import matplotlib.pyplot as plt
import time


# image = cv2.imread('images/2.png', cv2.IMREAD_GRAYSCALE)
# image[image == 255] = 0
# image[image!=0] = 1
# plt.imshow(image, cmap='gray')
# plt.show()

class CircleDetector:
    def __init__(self, image_path, kernel_size=11, threshold=0.95, start_point=(0, 0), resolution=0.25):
        self.image_path = image_path
        self.image = cv2.imread(self.image_path, cv2.IMREAD_GRAYSCALE)
        self.image[self.image == 255] = 0  # Set all pixel values of 255 to 0
        if kernel_size == 7:
            self.image[self.image == 225] = 0  # Set all pixel values of 255 to 0
        self.image[self.image != 0] = 1  # Set all non-zero pixel values to 1
        self.kernel_size = kernel_size
        self.threshold = threshold
        self.start_point = start_point
        self.resolution = resolution

    def detect_circles(self):
        kernel = np.zeros((self.kernel_size, self.kernel_size), dtype=np.uint8)
        cv2.circle(kernel, (self.kernel_size // 2, self.kernel_size // 2), self.kernel_size // 2, 1, 1)

        # Same test as sliding a window over every position, computed for the whole image at once:
        # window_sum = pixels set in the window, match = pixels set on the circle outline.
        half = self.kernel_size // 2
        image = self.image.astype(np.float32)
        window_sum = cv2.boxFilter(image, cv2.CV_32F, (self.kernel_size, self.kernel_size),
                                   normalize=False, borderType=cv2.BORDER_CONSTANT)
        match = cv2.filter2D(image, cv2.CV_32F, kernel.astype(np.float32), borderType=cv2.BORDER_CONSTANT)
        # Sums are whole numbers; rounding removes float noise from OpenCV's filtering
        window_sum = np.rint(window_sum)[half:-half, half:-half]
        match = np.rint(match)[half:-half, half:-half]

        sim = match.astype(np.float32) / np.float32(np.sum(kernel))
        hit = (window_sum >= 14) & (sim >= self.threshold)
        rows, cols = np.nonzero(hit)  # row-major order, like the original loop

        plots = [(j + half, i + half) for i, j in zip(rows.tolist(), cols.tolist())]
        plots = [(x * self.resolution + self.start_point[0], self.start_point[1] - y * self.resolution) for x, y in
                 plots]
        return plots

    # def display_circles(self, circles):
    #     """
    #     Display the detected circles on the image.
    #     """
    #     # image_with_circles = np.zeros_like(self.image, dtype=np.uint8)
    #     image = cv2.imread(self.image_path)
    #     for center in circles:
    #         cv2.circle(image, (center[0] - self.start_point[0], center[1] - self.start_point[1]), self.kernel_size // 2,
    #                    (255, 0, 0), 1)
    #     cv2.imwrite('image.jpg', image)
        # plt.imshow(image)
        # plt.axis('off')
        # plt.show()
        # plt.imshow(image)


# if __name__ == "__main__":
#     start = time.time()
#     detector = CircleDetector(image_path='source/1201000_6060000_1202000_6061000.png', kernel_size=7, threshold=1,
#                               start_point=(30, 40))
#     circles = detector.detect_circles()
#     print(circles)
#     print(f"Found {len(circles)} centers")
#     end = time.time()
#     print(f"Time taken: {end - start:.2f} seconds")
#     detector.display_circles(circles)
