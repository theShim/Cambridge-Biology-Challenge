import cv2
import numpy as np

class mpHands:
    import mediapipe as mp
    def __init__(self,maxHands=2,tol1=.5,tol2=.5):
        self.hands=self.mp.solutions.hands.Hands(static_image_mode=False,max_num_hands=maxHands,min_detection_confidence=tol1,min_tracking_confidence=tol2)
    def marks(self,frame):
        myHands=[]
        handsType=[]
        frameRGB=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        results=self.hands.process(frameRGB)
        if results.multi_hand_landmarks != None:
            for hand in results.multi_handedness:
                handtype= hand.classification[0].label
                handsType.append(handtype)
            for handLandmarks in results.multi_hand_landmarks:
                myHand=[]
                for landmark in handLandmarks.landmark:
                    myHand.append((int(landmark.x*width),int(landmark.y*height)))
                myHands.append(myHand)
        
        return myHands,handsType
    
width=1280
height = 720

cam = cv2.VideoCapture(0,cv2.CAP_DSHOW)
cam.set(cv2.CAP_PROP_FRAME_WIDTH, width)
cam.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
cam.set(cv2.CAP_PROP_FPS, 30)
cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG')) #sets the codec and the formatting of the camera
cv2.namedWindow('game')

findHands=mpHands()
paddlewidth=25
paddleheight=100
down=5
right=5
centre=(width//2,height//2)
radius=7
text= 'SPEED: ' + str(abs(right))
tempright=10
while True:
    black=np.zeros([720,1280,3],dtype=np.uint8)
    ignore,frame= cam.read()
    handData,handsType=findHands.marks(frame)
    for hand,handType in zip(handData,handsType):
        if handType=='Right':#actual left
            handColor=(255,0,0)
            cv2.rectangle(black,(0,hand[8][1]-paddleheight//2),(paddlewidth,hand[8][1]+paddleheight//2),handColor, -1)
        if handType=='Left':#actual right
            handColor=(0,0,255)
            cv2.rectangle(black,(1280-paddlewidth,hand[8][1]-paddleheight//2),(1280,hand[8][1]+paddleheight//2),handColor, -1)
        cv2.circle(frame,hand[8],10,handColor,2) 
    cv2.circle(black,centre,radius,(0,255,0),-1)
    cv2.putText(black,text,(width//2-50,30), cv2.FONT_HERSHEY_COMPLEX, 1, (0,255,0),2)

    for hand, handType in zip(handData, handsType):
        if handType=='Left': 
            if width-paddlewidth <= (centre[0]+ radius) and centre[1] > hand[8][1]-paddleheight//2 and centre[1]<hand[8][1]+paddleheight//2:
                right *= -1
                right-= 3
                text= 'SPEED: ' + str(abs(right))
        if handType=='Right':
            if paddlewidth >= centre[0]+ radius and centre[1] > hand[8][1]-paddleheight//2 and centre[1]<hand[8][1]+paddleheight//2:
                right *= -1
                right+= 3
                text= 'SPEED: ' + str(abs(right))
    if centre[0]+radius > width:
        text='GAME OVER, BLUE WINS.'
        print(text)
        break
    if centre[0]-radius < 0:
        text='GAME OVER, RED WINS'
        print(text)
        break
    if centre[1] - radius < 0:
        down*= -1
    if centre[1] + radius > height:
        down *= -1

    print(centre)
    if (centre[0]<70 and right<0):
        centre= (centre[0]-10, centre[1]+down)
    elif (centre[0]>1210 and right>0):
        centre= (centre[0]+10, centre[1]+down)
    else:
        centre= centre= (centre[0]+right, centre[1]+down)
    cv2.imshow('webcam',frame)
    cv2.moveWindow('webcam',0,0)
    cv2.imshow('game', black)
    cv2.resize(black,(1280,720))
    cv2.moveWindow('game',2000,0)
    if cv2.waitKey(1) & 0xff == ord('q'):
        break

cam.release()