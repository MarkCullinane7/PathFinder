import matplotlib.pyplot as plt
import numpy as np
import time
import matplotlib.animation as animation
import heapq
from utils import *
from grid import *
import math
from _collections_abc import ItemsView
from flatbuffers.packer import boolean
from pygments.lexers.asn1 import Asn1Lexer
#from fontTools.afmLib import path

def gen_polygons(worldfilepath):
    polygons = []
    with open(worldfilepath, "r") as f:
        lines = f.readlines()
        lines = [line[:-1] for line in lines]
        for line in lines:
            polygon = []
            pts = line.split(';')
            for pt in pts:
                xy = pt.split(',')
                polygon.append(Point(int(xy[0]), int(xy[1])))
                #print(polygon[0].x)
                #print(polygon[0].y)
            polygons.append(polygon)
    return polygons

def checkValid(x, y, polygonType, direction, visitedPoints):
    if x < 0 or x > 49:
        return -1
    if y < 0 or y > 49:
        return -1       #Invalid if at edges of bounds.
    if Point(x, y) in visitedPoints:
        return -1       #Invalid if a visited point.
    for currShape in polygonType:
        key = 0
        prevPoint = Point(53, 53)
        completeShape = currShape.copy()
        completeShape.append(currShape[0])
        #for indivPoint in currShape:
        for indivPoint in completeShape:
            key = 0
            endPoint = indivPoint
            if prevPoint != Point(53, 53): #NOW FIND ALL POINTS BETWEEN POINTS
                slope = 0
                if endPoint.x == prevPoint.x: #If both points of line are on x axis...
                    if min(endPoint.y, prevPoint.y) <= y <= max(endPoint.y, prevPoint.y) and x == endPoint.x: #If test y is between both points, and test x is on the x axis... 
                        return 0
                if endPoint.y == prevPoint.y: #Same as above
                    if min(endPoint.x, prevPoint.x) <= x <= max(endPoint.x, prevPoint.x) and y == endPoint.y:
                        return 0
                if endPoint.x != prevPoint.x and endPoint.y != prevPoint.y: #If points aren't equal (so slope doesn't give error)
                    if direction == "up" or direction == "down": #
                        slope = (endPoint.y - prevPoint.y)/(endPoint.x - prevPoint.x) #SLOPE IS ANS EACH X FROM INITIAL
                    if direction == "left" or direction == "right":
                        slope = (endPoint.x - prevPoint.x)/(endPoint.y - prevPoint.y)
                xTrack = prevPoint.x
                yTrack = prevPoint.y
                while key == 0:
                    if xTrack == endPoint.x and (direction == "up" or direction == "down"): #If up or down, it iterates by x + 1.
                        key = 1 #still has to check through once
                    elif yTrack == endPoint.y and (direction == "left" or direction == "right"):
                        key = 1
                    if round(xTrack, 3) == x and round(yTrack, 3) == y: #If any point on the line is directly equal to x and y, return 0
                        return 0
                    elif direction == "up":
                        if round(yTrack, 3) < y and y - yTrack <= 1 and xTrack == x:    
                            return -1
                    elif direction == "right":
                        if round(xTrack, 3) < x and  x - xTrack <= 1 and yTrack == y:
                            return -1
                    elif direction == "down":
                        if round(yTrack, 3) > y and round(yTrack, 3) - y <= 1 and xTrack == x:
                            return -1
                    elif direction == "left":
                        if round(xTrack, 3) > x and round(xTrack, 3) - x <= 1 and yTrack == y:
                            return -1
                    if direction == "up" or direction == "down":
                        if xTrack < endPoint.x:
                            xTrack = xTrack + 1
                        elif xTrack > endPoint.x:
                            xTrack = xTrack - 1
                        if round(yTrack, 3) < endPoint.y and slope != 0:
                            yTrack = yTrack + abs(slope)
                        elif round(yTrack, 3) > endPoint.y and slope != 0:
                            yTrack = yTrack - abs(slope)
                    elif direction == "left" or direction == "right":
                        if yTrack < endPoint.y:
                            yTrack = yTrack + 1
                        elif yTrack > endPoint.y:
                            yTrack = yTrack - 1
                        if round(xTrack, 3) < endPoint.x and slope != 0:
                            xTrack = xTrack + abs(slope)
                        elif round(xTrack, 3) > endPoint.x and slope != 0:
                            xTrack = xTrack - abs(slope)
            prevPoint = endPoint
    return 1

def calcCost(myPath):
    firstPoint = Point(60, 60)
    emptyPoints = [(Point(80, 80))]
    insideTurf = -1 #starts off by default
    everTurf = -1 #also off by default
    totalCost = 0
    for curPoint in myPath:
        everTurf = -1
        if insideTurf == 1:
            everTurf = 1
        if firstPoint != Point(60, 60): #Now that two points are set, find value between the points
            if curPoint == Point(firstPoint.x, firstPoint.y + 1): #If point goes up...
                if checkValid(curPoint.x, curPoint.y, tpolygons, "up", emptyPoints) == -1:
                    insideTurf = insideTurf * -1

            elif curPoint == Point(firstPoint.x + 1, firstPoint.y): #If point goes up...
                if checkValid(curPoint.x, curPoint.y, tpolygons, "right", emptyPoints) == -1:
                    insideTurf = insideTurf * -1
            elif curPoint == Point(firstPoint.x, firstPoint.y - 1): #If point goes up...
                if checkValid(curPoint.x, curPoint.y, tpolygons, "down", emptyPoints) == -1:
                    insideTurf = insideTurf * -1
            elif curPoint == Point(firstPoint.x - 1, firstPoint.y): #If point goes up...
                if checkValid(curPoint.x, curPoint.y, tpolygons, "left", emptyPoints) == -1:
                    insideTurf = insideTurf * -1
        if everTurf == -1:
            totalCost = totalCost + 1
        elif everTurf == 1:
            totalCost = totalCost + 1.5
        firstPoint = curPoint
    #print("Total cost is: " + str(totalCost))
    return totalCost

def calcSLD(thisPoint, dest):
    totalDistance = math.sqrt((dest.x - thisPoint.x)**2 + (dest.y - thisPoint.y)**2)
    return totalDistance

def makeExamplePath(startingPoint):
    examplePath = [startingPoint]
    examplePath.append(Point(examplePath[-1].x + 1, examplePath[-1].y))
    examplePath.append(Point(examplePath[-1].x + 1, examplePath[-1].y))
    examplePath.append(Point(examplePath[-1].x + 1, examplePath[-1].y))
    examplePath.append(Point(examplePath[-1].x + 1, examplePath[-1].y))
    examplePath.append(Point(examplePath[-1].x, examplePath[-1].y + 1))
    examplePath.append(Point(examplePath[-1].x, examplePath[-1].y + 1))
    examplePath.append(Point(examplePath[-1].x, examplePath[-1].y + 1))
    return examplePath

def makeDFSPath(startingPoint, finishPoint): #COMPLETE
    frontier = [startingPoint] #Frontier starts with only starting point.
    totalNodes = 1;
    DFSPath = []
    visitedPoints = [startingPoint]
    while frontier: #for every item in frontier...
        relativePosition = frontier.pop() #The relative position is top of frontier.
        DFSPath.append(relativePosition)
        if relativePosition == finishPoint:
            print("Total nodes visited: " + str(len(visitedPoints)))
            return DFSPath
        numChildren = 0
        if checkValid(relativePosition.x, relativePosition.y + 1, epolygons, "up", visitedPoints) == 1:
            frontier.append(Point(relativePosition.x, relativePosition.y + 1))
            visitedPoints.append(frontier[-1])
            numChildren = numChildren + 1
            totalNodes = totalNodes + 1
        if checkValid(relativePosition.x + 1, relativePosition.y, epolygons, "right", visitedPoints) == 1:
            frontier.append(Point(relativePosition.x + 1, relativePosition.y))
            visitedPoints.append(frontier[-1])
            numChildren = numChildren + 1
            totalNodes = totalNodes + 1
        if checkValid(relativePosition.x, relativePosition.y - 1, epolygons, "down", visitedPoints) == 1:
            frontier.append(Point(relativePosition.x, relativePosition.y - 1))
            visitedPoints.append(frontier[-1])
            numChildren = numChildren + 1
            totalNodes = totalNodes + 1
        if checkValid(relativePosition.x - 1, relativePosition.y, epolygons, "left", visitedPoints) == 1:
            frontier.append(Point(relativePosition.x - 1, relativePosition.y))
            visitedPoints.append(frontier[-1])
            numChildren = numChildren + 1
            totalNodes = totalNodes + 1
        if numChildren == 0:
            key2 = 0
            while key2 == 0:
                DFSPath.pop() #Remove last item of DFSPath until adjacent is what is on top of frontier.
                if Point(DFSPath[-1].x, DFSPath[-1].y + 1) == frontier[-1]:
                    key2 = 1
                if Point(DFSPath[-1].x + 1, DFSPath[-1].y) == frontier[-1]:
                    key2 = 1
                if Point(DFSPath[-1].x, DFSPath[-1].y - 1) == frontier[-1]:
                    key2 = 1
                if Point(DFSPath[-1].x - 1, DFSPath[-1].y) == frontier[-1]:
                    key2 = 1
        
    return -1

def makeBFSPath(startingPoint, finishPoint): #DONE
    frontier = [startingPoint] #Frontier starts with only starting point.
    BFSPaths = [frontier.copy()]
    visitedPoints = [startingPoint]
    #Do away with frontier for this one... BFSPaths will serve the purpose of frontier,
    while BFSPaths:    
        currPath = BFSPaths.pop(0)
        if currPath[-1] == finishPoint:
            print("Explored nodes: " + str(len(visitedPoints)))
            return currPath
        numChildren = 0
        
        if checkValid(currPath[-1].x, currPath[-1].y + 1, epolygons, "up", visitedPoints) == 1:
            BFSPaths.append(currPath.copy())
            BFSPaths[-1].append(Point(currPath[-1].x, currPath[-1].y + 1))
            visitedPoints.append(BFSPaths[-1][-1]) 
            numChildren = numChildren + 1
        if checkValid(currPath[-1].x + 1, currPath[-1].y, epolygons, "right", visitedPoints) == 1:
            BFSPaths.append(currPath.copy())
            BFSPaths[-1].append(Point(currPath[-1].x + 1, currPath[-1].y))
            visitedPoints.append(BFSPaths[-1][-1]) 
            numChildren = numChildren + 1
        if checkValid(currPath[-1].x, currPath[-1].y - 1, epolygons, "down", visitedPoints) == 1:
            BFSPaths.append(currPath.copy())
            BFSPaths[-1].append(Point(currPath[-1].x, currPath[-1].y - 1))
            visitedPoints.append(BFSPaths[-1][-1]) 
            numChildren = numChildren + 1
        if checkValid(currPath[-1].x - 1, currPath[-1].y, epolygons, "left", visitedPoints) == 1:
            BFSPaths.append(currPath.copy())
            BFSPaths[-1].append(Point(currPath[-1].x - 1, currPath[-1].y))
            visitedPoints.append(BFSPaths[-1][-1]) 
            numChildren = numChildren + 1
    return -1

def makeGBFSPath(startingPoint, finishPoint): #COMPLETE
    frontier = [startingPoint] #Frontier starts with only starting point.
    totalNodes = 1;
    GBFSPath = []
    visitedPoints = [startingPoint]
    while frontier: #for every item in frontier...
        relativePosition = frontier.pop() #The relative position is top of frontier.
        GBFSPath.append(relativePosition)
        if relativePosition == finishPoint:
            print("Total nodes visited: " + str(len(visitedPoints)))
            return GBFSPath
        
        #GBFS only backtracks when absolutely necessary. It takes the path with the least distance, so...
        #for each node, put potential nodes in a list to be sorted from distance to destination.
        #When the list is sorted, add them to the frontier with highest priority (smallest) on the end (appended last)
        
        numChildren = 0
        waitList = []
        if checkValid(relativePosition.x, relativePosition.y + 1, epolygons, "up", visitedPoints) == 1:
            #frontier.append(Point(relativePosition.x, relativePosition.y + 1))
            
            #waitList.append(Point(relativePosition.x, relativePosition.y + 1))
            #visitedPoints.append(waitList[-1])
            waitList.insert(0, Point(relativePosition.x, relativePosition.y + 1))
            visitedPoints.append(waitList[0])
            numChildren = numChildren + 1
            totalNodes = totalNodes + 1
        if checkValid(relativePosition.x + 1, relativePosition.y, epolygons, "right", visitedPoints) == 1:
            waitList.insert(0, Point(relativePosition.x + 1, relativePosition.y))
            visitedPoints.append(waitList[0])
            numChildren = numChildren + 1
            totalNodes = totalNodes + 1
        if checkValid(relativePosition.x, relativePosition.y - 1, epolygons, "down", visitedPoints) == 1:
            waitList.insert(0, Point(relativePosition.x, relativePosition.y - 1))
            visitedPoints.append(waitList[0])
            numChildren = numChildren + 1
            totalNodes = totalNodes + 1
        if checkValid(relativePosition.x - 1, relativePosition.y, epolygons, "left", visitedPoints) == 1:
            waitList.insert(0, Point(relativePosition.x - 1, relativePosition.y))
            visitedPoints.append(waitList[0])
            numChildren = numChildren + 1
            totalNodes = totalNodes + 1
        isSorted = -1
        while isSorted == -1:
            isSorted = 1
            for i in range(len(waitList)):
                if i < len(waitList) - 1: 
                    if calcSLD(waitList[i + 1], finishPoint) > calcSLD(waitList[i], finishPoint):
                        waitList.insert(i + 1 + 1, waitList[i])
                        waitList.pop(0)
                        isSorted = -1
        for item in waitList:
            frontier.append(item)
        #for i in range(len(waitList)):
        #    if i < len(waitList) - 1:    
        
        if numChildren == 0:
            key2 = 0
            while key2 == 0:
                GBFSPath.pop() #Remove last item of DFSPath until adjacent is what is on top of frontier.
                if Point(GBFSPath[-1].x, GBFSPath[-1].y + 1) == frontier[-1]:
                    key2 = 1
                if Point(GBFSPath[-1].x + 1, GBFSPath[-1].y) == frontier[-1]:
                    key2 = 1
                if Point(GBFSPath[-1].x, GBFSPath[-1].y - 1) == frontier[-1]:
                    key2 = 1
                if Point(GBFSPath[-1].x - 1, GBFSPath[-1].y) == frontier[-1]:
                    key2 = 1
        
    return -1

def findFn(path, dest):
    Fn = calcCost(path) + calcSLD(path[-1], dest)
    return Fn

def findPosition(myNum, myList):
    isSorted = -1
    while isSorted == -1:
        isSorted = 1
        for i in range(len(myList)): 
            if myNum <= myList[i]:
                return i
        
def makeSPath(startingPoint, finishPoint): #DONE
    #Need to constantly sort by cheapest, so cheapest points must go at SPath[0]
    frontier = [startingPoint] #Frontier starts with only starting point.
    SPaths = [frontier.copy()]
    SPathsFn = [findFn(frontier, finishPoint)]
    visitedPoints = [startingPoint]
    #Do away with frontier for this one... BFSPaths will serve the purpose of frontier,
    while SPaths:    
        currPath = SPaths.pop(0)
        SPathsFn.pop(0)
        if currPath[-1] == finishPoint:
            print("Explored nodes: " + str(len(visitedPoints)))
            return currPath
        numChildren = 0
        
        if checkValid(currPath[-1].x, currPath[-1].y + 1, epolygons, "up", visitedPoints) == 1:
            myIndex = findPosition(findFn(currPath.copy, finishPoint), SPathsFn)
            SPaths.append(currPath.copy())
            SPaths[-1].append(Point(currPath[-1].x, currPath[-1].y + 1))
            visitedPoints.append(SPaths[-1][-1]) 
            numChildren = numChildren + 1
        if checkValid(currPath[-1].x + 1, currPath[-1].y, epolygons, "right", visitedPoints) == 1:
            SPaths.append(currPath.copy())
            SPaths[-1].append(Point(currPath[-1].x + 1, currPath[-1].y))
            visitedPoints.append(SPaths[-1][-1]) 
            numChildren = numChildren + 1
        if checkValid(currPath[-1].x, currPath[-1].y - 1, epolygons, "down", visitedPoints) == 1:
            SPaths.append(currPath.copy())
            SPaths[-1].append(Point(currPath[-1].x, currPath[-1].y - 1))
            visitedPoints.append(SPaths[-1][-1]) 
            numChildren = numChildren + 1
        if checkValid(currPath[-1].x - 1, currPath[-1].y, epolygons, "left", visitedPoints) == 1:
            SPaths.append(currPath.copy())
            SPaths[-1].append(Point(currPath[-1].x - 1, currPath[-1].y))
            visitedPoints.append(SPaths[-1][-1]) 
            numChildren = numChildren + 1
        
        isSorted = -1 #f(n) = g(n) + h(n)
        #TOO SLOW. Solution? Sort only the new one in.
        '''while isSorted == -1:
            isSorted = 1
            for i in range(len(SPaths)):
                if i < len(SPaths) - 1: 
                    #f(n) = g(n) + h(n)
                    f2 = calcCost(SPaths[i + 1]) + calcSLD(SPaths[i + 1][-1], finishPoint)
                    f1 = calcCost(SPaths[i]) + calcSLD(SPaths[i][-1], finishPoint)
                    if f2 < f1:
                        
                        SPaths.insert(i + 1 + 1, SPaths[i])
                        SPaths.pop(0)
                        isSorted = -1'''
        '''for i in range(4):
            for i in range(len(SPaths)):
                if i < len(SPaths) - 1: 
                    #f(n) = g(n) + h(n)
                    f2 = calcCost(SPaths[i + 1]) + calcSLD(SPaths[i + 1][-1], finishPoint)
                    f1 = calcCost(SPaths[i]) + calcSLD(SPaths[i][-1], finishPoint)
                    if f1 > f2:
                            
                        SPaths.insert(i + 1 + 1, SPaths[i])
                        SPaths.pop(0)'''
                    
        print(SPaths[0][-1])
    return -1

def makeSPathTrue(startingPoint, finishPoint):
    frontier = [] #List of all unfinished paths that may be revisited later
    counter = 0

    initial_g = 0
    initial_f = initial_g + calcSLD(startingPoint, finishPoint)

    heapq.heappush(frontier, (initial_f, counter, initial_g, [startingPoint]))

    bestCosts = {}
    bestCosts[(startingPoint.x, startingPoint.y)] = 0

    while frontier:
        current_f, _, current_g, currPath = heapq.heappop(frontier)
        currPoint = currPath[-1]

        if currPoint == finishPoint:
            print("Explored nodes: " + str(len(bestCosts)))
            return currPath

        directions = [
            (0, 1, "up"),
            (1, 0, "right"),
            (0, -1, "down"),
            (-1, 0, "left")
        ]

        for dx, dy, dirName in directions:
            newX = currPoint.x + dx
            newY = currPoint.y + dy

            if checkValid(newX, newY, epolygons, dirName, []) == 1:
                newPoint = Point(newX, newY)

                stepCost = 1
                if checkValid(newX, newY, tpolygons, dirName, []) == -1:
                    stepCost = 1.5

                newG = current_g + stepCost
                coord = (newPoint.x, newPoint.y)

                if coord not in bestCosts or newG < bestCosts[coord]:
                    bestCosts[coord] = newG

                    newPath = currPath.copy()
                    newPath.append(newPoint)

                    newF = newG + calcSLD(newPoint, finishPoint)

                    counter += 1
                    heapq.heappush(frontier, (newF, counter, newG, newPath))

        print(currPoint)

    return -1

def drawPath(givenPath):
    for i in range(len(givenPath)-1):
        draw_result_line(ax, [givenPath[i].x, givenPath[i+1].x], [givenPath[i].y, givenPath[i+1].y])
        #plt.pause(0.1)
        plt.pause(0.0000000001)
    plt.show()
    return 0
    

if __name__ == "__main__":
    epolygons = gen_polygons('TestingGrid/world1_enclosures.txt')
    tpolygons = gen_polygons('TestingGrid/world1_turfs.txt')
    
    source = Point(8, 10)
    dest = Point(43, 45)

    fig, ax = draw_board()
    
    draw_grids(ax)
    draw_source(ax, source.x, source.y)  # source point
    draw_dest(ax, dest.x, dest.y)  # destination point
    
    # Draw enclosure polygons
    for polygon in epolygons:
        for p in polygon:
            draw_point(ax, p.x, p.y)
    for polygon in epolygons:
        for i in range(0, len(polygon)):
            draw_line(ax, [polygon[i].x, polygon[(i+1)%len(polygon)].x], [polygon[i].y, polygon[(i+1)%len(polygon)].y])
    
    # Draw turf polygons
    for polygon in tpolygons:
        for p in polygon:
            draw_green_point(ax, p.x, p.y)
    for polygon in tpolygons:
        for i in range(0, len(polygon)):
            draw_green_line(ax, [polygon[i].x, polygon[(i+1)%len(polygon)].x], [polygon[i].y, polygon[(i+1)%len(polygon)].y])

    #### Here call your search to compute and collect res_path
    res_path = makeExamplePath(source)
    #DFS_path = makeDFSPath(source, dest)
    #GBFS_path = makeGBFSPath(source, dest)
    #drawPath(DFS_path)
    #BFS_path = makeBFSPath(source, dest)
    #drawPath(GBFS_path)
    validChoice = False
    pathChoice = ""
    while not validChoice:
        print("Select path type by integer:\n")
        print("1) Depth First Search\n2) Breadth First Search \n3) Greedy Best-First Search \n4) A* Search")
        user_choice = input()
        try:
            val = int(user_choice)
            validChoice = True
            if val == 1:
                pathChoice = makeDFSPath(source,dest)
                fig.canvas.manager.set_window_title("Depth First Search")
            elif val == 2:
                pathChoice = makeBFSPath(source, dest)
                fig.canvas.manager.set_window_title("Breadth First Search")
            elif val == 3:
                pathChoice = makeGBFSPath(source, dest)
                fig.canvas.manager.set_window_title("Greedy Best-First Search")
            elif val == 4:
                pathChoice = makeSPathTrue(source, dest)
                fig.canvas.manager.set_window_title("A* Search")
            else:
                print("Integer must be 1 - 4.\n")
                validChoice = False
        except ValueError:
            print("No, that is not an integer.\n")
    
    drawPath(pathChoice)
    #S_path = makeSPathTrue(source, dest)
    #drawPath(S_path)
    #calcCost(DFS_path)
    #drawPath(DFS_path)
    #print(calcSLD(source, dest))
    #drawPath(res_path)
    testPoints = [(source)]
    #print(calcSLD(Point(8, 11), dest))
    #print(calcSLD(Point(9, 10), dest))
    #BFS_path = makeBFSPath(source, dest)
    print(calcCost(pathChoice))

