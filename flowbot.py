import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
import sys
import time

def find_empty(level):
    for i in range(len(level)):
        for j in range(len(level[0])):
            if level[i][j] == 0:
                return [i,j]
    return

def find_heads(level):
    d = defaultdict(list)
    for i in range(len(level)):
        for j in range(len(level[0])):
            if level[i][j] != 0:
                d[level[i][j]].append([i, j])
    return d

def board_full(level):
    for i in range(len(level)):
        for j in range(len(level[0])):
            if level[i][j] == 0:
                return False
    return True

def find_grow(level,heads):
    index_min = 0
    min_dist = sys.maxsize
    for key in heads:
        if key == 0:
            continue
        dist = abs(heads[key][0][0] - heads[key][1][0]) + abs(heads[key][0][1] - heads[key][1][1]) 
        if dist < min_dist and dist != 0:
            min_dist = dist
            index_min = key
    return index_min

def find_neighbors(level,pos):
    max_col = len(level[0])
    max_row = len(level)
    neighbors= []
    if pos[0]-1 >= 0:
        neighbors.append([pos[0]-1,pos[1]])
    if pos[0]+1 < max_row:
        neighbors.append([pos[0]+1,pos[1]])
    if pos[1]-1 >= 0:
        neighbors.append([pos[0],pos[1]-1])
    if pos[1]+1 < max_col:
        neighbors.append([pos[0],pos[1]+1])
    return neighbors

def find_head_neighbors(level,pos,partner):
    max_col = len(level[0])
    max_row = len(level)
    neighbors= []
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        nr, nc = pos[0]+dr, pos[1]+dc
        if 0 <= nr < max_row and 0 <= nc < max_col:
            if level[nr][nc] == 0 or [nr,nc] == partner:
                neighbors.append([nr,nc])
    return neighbors


def apply_forced(level,heads):
    undo_log = []
    changed = True
    while changed:
        changed = False
        for color in heads:
            for i in range(2):
                if heads[color][0] == heads[color][1]:
                    break
                legal = find_head_neighbors(level,heads[color][i],heads[color][1-i])
                if len(legal) == 0:
                    return undo_log, "CONTRADICTION"
                if len(legal)  == 1:
                    old_pos = heads[color][i]
                    new_pos = legal[0]
                    was_completion = (new_pos == heads[color][1-i])
                    undo_log.append((color, i, old_pos, new_pos, was_completion))

                    level[legal[0][0]][legal[0][1]] = color
                    heads[color][i] = legal[0]
                    changed = True
    
    if find_grow(level,heads) == 0 and board_full(level):
        return undo_log, "SOLVED"
    return undo_log, "OK"

def undo_forced(level,heads,undo_log):
    for move in reversed(undo_log):
        color, i, old_pos, new_pos, was_completion = move
        heads[color][i] = old_pos
        if was_completion: continue
        level[new_pos[0]][new_pos[1]] = 0

def grow(level,heads):
    undo_log, status = apply_forced(level,heads)
    if status == "SOLVED": return level
    if status == "CONTRADICTION": 
        undo_forced(level,heads,undo_log)
        return
    
    head = find_grow(level,heads)
    if head == 0 and board_full(level):
        return level
    elif head == 0:
        return
    neighbors = find_neighbors(level,heads[head][0])
    for neighbor in neighbors:
        
        if level[neighbor[0]][neighbor[1]] != 0 and neighbor != heads[head][1]:
            continue
        temp = heads[head][0]
        level[neighbor[0]][neighbor[1]] = head
        heads[head][0] = neighbor

        end = grow(level,heads)
        if end is not None:
            heads[head][0] = temp
            return level
        if neighbor != heads[head][1]:
            level[neighbor[0]][neighbor[1]] = 0
        heads[head][0] = temp

    undo_forced(level,heads,undo_log)
    return






