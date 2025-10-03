"""
Sokoban Solver using SAT (Boilerplate)
--------------------------------------
Instructions:
- Implement encoding of Sokoban into CNF.
- Use PySAT to solve the CNF and extract moves.
- Ensure constraints for player movement, box pushes, and goal conditions.

Grid Encoding:
- 'P' = Player
- 'B' = Box
- 'G' = Goal
- '#' = Wall
- '.' = Empty space
"""

from pysat.formula import CNF
from pysat.solvers import Solver

# Directions for movement
DIRS = { (-1, 0) : 'U', (1, 0) : 'D',  (0, -1) : 'L',  (0, 1) : 'R', (0,0) : ''}
dirs = [(-1,0),(1,0),(0,-1),(0,1)]

class SokobanEncoder:
    def __init__(self, grid, T):
        """
        Initialize encoder with grid and time limit.

        Args:
            grid (list[list[str]]): Sokoban grid.
            T (int): Max number of steps allowed.
        """
        self.grid = grid
        self.T = T
        self.N = len(grid)
        self.M = len(grid[0])

        self.goals = []
        self.boxes = []
        self.player_start = None
        
        # TODO: Parse grid to fill self.goals, self.boxes, self.player_start
        self._parse_grid()

        self.num_boxes = len(self.boxes)
        self.cnf = CNF()
        

    def _parse_grid(self):
        """Parse grid to find player, boxes, and goals."""
        # TODO: Implement parsing logic
        for i in range(self.N):
            for j in range(self.M):
                cell = self.grid[i][j]
                if cell == 'G':
                    self.goals.append((i,j))
                elif cell == 'B':
                    self.boxes.append((i,j))
                elif cell == 'P':
                    self.player_start = (i,j)
        return

    # ---------------- Variable Encoding ----------------
    def var_player(self, x, y, t):
        """
        Variable ID for player at (x, y) at time t.
        """
        # TODO: Implement encoding scheme
        
        return self.M*self.N*t + x*self.M + y + 1
        

    def var_box(self, b, x, y, t):
        """
        Variable ID for box b at (x, y) at time t.
        """
        # TODO: Implement encoding scheme
        
        return self.M*self.N*(self.T+1)*(b+1) + self.M*self.N*t + x*self.M + y + 1
    
    

  

        

    # helper function to check boundary condition
    def in_grid(self,x,y):
        return 0<=x and x<self.N and 0<=y and y < self.M
    
    # ---------------- Encoding Logic ----------------
    def encode(self):
        """
        Build CNF constraints for Sokoban:
        - Initial state
        - Valid moves (player + box pushes)
        - Non-overlapping boxes
        - Goal condition at final timestep
        """
        # TODO: Add constraints for:
        
        for k in range(self.num_boxes):
            #initial positions of all the boxes
            self.cnf.append([self.var_box(k,self.boxes[k][0],self.boxes[k][1],0)])
        #initial position of the player
        self.cnf.append([self.var_player(self.player_start[0],self.player_start[1],0)])
        
        # Movements
        for i in range(self.N):
            for j in range(self.M):
                for t in range(1,self.T+1):
                    # Player can only go in adjacent cells
                    myclause = [-self.var_player(i,j,t),self.var_player(i,j,t-1)]
                    for k in range(4):
                        di, dj = dirs[k]
                        if self.in_grid(i+di,j+dj):
                            myclause.append(self.var_player(i+di,j+dj,t-1))
                    self.cnf.append(myclause)
                    for b in range(self.num_boxes):
                        myclauseb = [-self.var_box(b,i,j,t),self.var_box(b,i,j,t-1)]
                        for k in range(4):
                            di, dj = dirs[k]
                            if self.in_grid(i+di,j+dj): 
                                # a box can only go in adjacent cells
                                myclauseb.append(self.var_box(b,i+di,j+dj,t-1))
                            if self.in_grid(i+di,j+dj) and self.in_grid(i+2*di,j+2*dj):
                                # If a box moved then the player must have moved it
                                self.cnf.append([-self.var_box(b,i,j,t),-self.var_box(b,i+di,j+dj,t-1),self.var_player(i+di,j+dj,t)])
                                self.cnf.append([-self.var_box(b,i,j,t),-self.var_box(b,i+di,j+dj,t-1),self.var_player(i+2*di,j+2*dj,t-1)])
                            elif self.in_grid(i+di,j+dj) :
                                # There's no player outside the grid to move it , so it shouldn't move
                                self.cnf.append([-self.var_box(b,i,j,t),-self.var_box(b,i+di,j+dj,t-1)])
                        self.cnf.append(myclauseb)
                    # no box or player can go in a wall cell
                    if self.grid[i][j] == "#":
                        self.cnf.append([-self.var_player(i,j,t)])
                        for b in range(self.num_boxes):
                            self.cnf.append([-self.var_box(b,i,j,t)])
             
        # Two boxes cannot be in in the same cell at a time, similar case for player
        for i in range(self.N):
            for j in range(self.M):
                for t in range(self.T+1):
                    for b in range(self.num_boxes):
                        for bp in range(self.num_boxes):
                            if b!=bp:
                                self.cnf.append([-self.var_box(b,i,j,t),-self.var_box(bp,i,j,t)])
                        self.cnf.append([-self.var_box(b,i,j,t),-self.var_player(i,j,t)])
        
        # Goal conditions
        for b in range(self.num_boxes):
            mywin = []
            for (i,j) in self.goals:
                mywin.append(self.var_box(b,i,j,self.T))
            self.cnf.append(mywin)

        # a box/player cannot be in two cells at a time
        for i in range(self.N):
            for j in range(self.M):
                for ip in range(self.N):
                    for jp in range(self.M):
                        if i==ip and j==jp:
                            continue
                        else:
                            for t in range(self.T+1):
                                self.cnf.append([-self.var_player(i,j,t),-self.var_player(ip,jp,t)])
                                for b in range(self.num_boxes):
                                    self.cnf.append([-self.var_box(b,i,j,t),-self.var_box(b,ip,jp,t)])
                                    
        # the player and all the boxes should exist in the grid at all times
        for t in range(self.T+1):
            existp=[]
            for i in range(self.N):
                for j in range(self.M):
                    existp.append(self.var_player(i,j,t))
            self.cnf.append(existp)
            for b in range(self.num_boxes):
                exist = []
                for i in range(self.N):
                    for j in range(self.M):
                        exist.append(self.var_box(b,i,j,t))
                self.cnf.append(exist)
        
        return self.cnf


def decode(model, encoder):
    """
    Decode SAT model into list of moves ('U', 'D', 'L', 'R').

    Args:
        model (list[int]): Satisfying assignment from SAT solver.
        encoder (SokobanEncoder): Encoder object with grid info.

    Returns:
        list[str]: Sequence of moves.
    """
    N, M, T = encoder.N, encoder.M, encoder.T

    # TODO: Map player positions at each timestep to movement directions
    
    player_pos = []
    for num in model:
        if num>0 and num<=(M*N*(T+1)):
            t = (num - 1) // (M * N)
            rem = (num - 1) % (M * N)
            i = rem // M
            j = rem % M
            player_pos.append((t,i,j))
    player_pos.sort()
    ans = []
    for t in range(T): 
        (di,dj) = player_pos[t+1][1]-player_pos[t][1], player_pos[t+1][2]-player_pos[t][2]
        ans.append(DIRS[(di,dj)])
    return "".join(ans)
    

def solve_sokoban(grid, T):
    """
    DO NOT MODIFY THIS FUNCTION.

    Solve Sokoban using SAT encoding.

    Args:
        grid (list[list[str]]): Sokoban grid.
        T (int): Max number of steps allowed.

    Returns:
        list[str] or "unsat": Move sequence or unsatisfiable.
    """
    encoder = SokobanEncoder(grid, T)
    cnf = encoder.encode()

    with Solver(name='g3') as solver:
        solver.append_formula(cnf)
        if not solver.solve():
            return -1

        model = solver.get_model()
        if not model:
            return -1

        return decode(model, encoder)


