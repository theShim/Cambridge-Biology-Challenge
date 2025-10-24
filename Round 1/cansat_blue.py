import cv2
import numpy as np

# Define the range of blue color in HSV (adjust if needed)
lower_blue = np.array([100, 0, 0])
upper_blue = np.array([140, 255, 255])

# Start capturing from the webcam
cap = cv2.VideoCapture(0)

while True:
    # Capture frame-by-frame
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    
    if not ret:
        print("Failed to grab frame")
        break
    
    # Convert the frame to HSV color space
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
    # Create a mask for blue color
    mask = cv2.inRange(hsv, lower_blue, upper_blue)
    
    # Bitwise-AND mask and original image to extract blue areas
    blue_areas = cv2.bitwise_and(frame, frame, mask=mask)
    
    # Calculate the intensity of the blue regions
    # Convert blue areas to grayscale for intensity analysis
    blue_gray = cv2.cvtColor(blue_areas, cv2.COLOR_BGR2GRAY)
    
    mean_intensity = cv2.mean(blue_gray, mask=mask)[0] 
    
    # Display the intensity on the screen
    cv2.putText(frame, f"Blue Intensity: {mean_intensity:.2f}", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2, cv2.LINE_AA)
    
    # Show the original frame and the blue mask
    cv2.imshow("Original Frame", frame)
    cv2.imshow("Blue Areas", blue_areas)

    # Break the loop if 'q' is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release the capture and close windows
cap.release()
cv2.destroyAllWindows()
