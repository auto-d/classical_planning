import heapq

# Domain definition : Below schemas code for states that must be matched prior to fluent modification
actions = [
    {
        'name': 'Prep LaunchVehicle(Spacecraft)',
        'preconditions': {"On(Earth,LaunchVehicle)", "On(Earth,Spacecraft)", "Empty(LaunchVehicle)"},
        'add_list': {"On(LaunchVehicle,Spacecraft)"},
        'delete_list': {"On(Earth,Spacecraft)", "Empty(LaunchVehicle)"}
    },
    {
        'name': 'Prep LaunchVehicle(Lander)',
        'preconditions': {"On(Earth,LaunchVehicle)", "On(Earth,Lander)","Empty(LaunchVehicle)"},
        'add_list': {"On(LaunchVehicle,Lander)"},
        'delete_list': {"On(Earth,Lander)","Empty(LaunchVehicle)"}
    },
        {
        'name': 'Prep LaunchVehicle(FuelCell)',
        'preconditions': {"On(Earth,LaunchVehicle)", "On(Earth,FuelCell)", "Empty(LaunchVehicle)"},
        'add_list': {"On(LaunchVehicle, FuelCell)"},
        'delete_list': {"On(Earth,FuelCell)", "Empty(LaunchVehicle)"}
    },
        {
        'name': 'Embark SpaceCraft(Crew)',
        'preconditions': {"On(LaunchVehicle,Spacecraft)", "On(Earth,Crew)"},
        'add_list': {"On(Spacecraft,Crew)"},
        'delete_list': {"On(Earth,Crew)"}
    },
    {
        'name': 'Orbital Launch',
        'preconditions': {"On(Earth,LaunchVehicle)"},
        'add_list': {"Orbit(Earth,LaunchVehicle)"},
        'delete_list': {"On(Earth,LaunchVehicle)"}
    },
    {
        'name': 'Recover LaunchVehcle',
        'preconditions': {"Orbit(Earth,LaunchVehicle)"},
        'add_list': {"On(Earth,LaunchVehicle) "},
        'delete_list': {"Orbit(Earth,LaunchVehicle)"}
    },
    {
        'name': 'Dock Spacecraft',
        'preconditions': {"Orbit(Earth,LaunchVehicle)", "On(LaunchVehicle,Spacecraft)"},
        'add_list': {"Orbit(Earth,Spacecraft)", "Empty(LaunchVehicle)"},
        'delete_list': {"On(LaunchVehicle,Spacecraft)"}
    },
    {
        'name': 'Transload Lander',
        'preconditions': {"Orbit(Earth,LaunchVehicle)", "On(LaunchVehicle, Lander)"},
        'add_list': {"Orbit(Earth, Lander)", "Empty(LaunchVehicle)"},
        'delete_list': {"On(LaunchVehicle,Lander)"}
    },
    {
        'name': 'Transload Fuel Cell',
        'preconditions': {"Orbit(Earth,LaunchVehicle)", "On(LaunchVehicle,FuelCell)"},
        'add_list': {"Orbit(Earth,FuelCell)", "Empty(LaunchVehicle)"},
        'delete_list': {"On(LaunchVehicle,FuelCell)"}
    },
    {
        'name': 'Prep Spacecraft (Lander)',
        'preconditions': {"Orbit(Earth,Spacecraft)", "Orbit(Earth,Lander)"},
        'add_list': {"On(Spacecraft,Lander)"},
        'delete_list': {"Orbit(Earth,Lander)"}
    },
            {
        'name': 'Prep Spacecraft (Fuel)',
        'preconditions': {"Orbit(Earth,Spacecraft)", "Orbit(Earth,FuelCell)"},
        'add_list': {"On(Spacecraft,FuelCell)"},
        'delete_list': {"Orbit(Earth,FuelCell)"}
    },
    {
        'name': 'Translunar boost',
        'preconditions': {"Orbit(Earth,Spacecraft)", "On(Spacecraft,FuelCell)", "On(Spacecraft,Lander)", "On(Spacecraft,Crew)"},
        'add_list': {"Orbit(Moon,Spacecraft)"},
        'delete_list': {"Orbit(Earth,Spacecraft)"}
    },
    {
        'name': 'Lunar Landing',
        'preconditions': {"Orbit(Moon,Spacecraft)", "On(Spacecraft, Lander)", "On(Spacecraft,Crew)"},
        'add_list': {"On(Lander, Crew)", "On(Moon,Lander)"},
        'delete_list': {"On(Spacecraft,Lander)", "On(Spacecraft,Crew)"}
    },
]

# Planner!

def is_applicable(state, action):
    """
    Check if an action can be executed in the current state.
    
    Args:
        state: A set of strings representing true facts (fluents)
               e.g., {"Clear(A)", "OnTable(A)", "ArmEmpty"}
        action: A dictionary with keys:
               - 'name': Action name (e.g., "Stack(A,B)")
               - 'preconditions': Set of facts that must be true
               - 'add_list': Set of facts to add
               - 'delete_list': Set of facts to remove
    
    Returns:
        bool: True if ALL preconditions are in the state, False otherwise
    
    Example:
        state = {"Holding(A)", "Clear(B)", "OnTable(B)"}
        action = {
            'name': 'Stack(A,B)',
            'preconditions': {"Holding(A)", "Clear(B)"},
            'add_list': {"On(A,B)", "Clear(A)", "ArmEmpty"},
            'delete_list': {"Holding(A)", "Clear(B)"}
        }
        is_applicable(state, action)  # Should return True
    """
    return action['preconditions'].issubset(state)

def apply_action(state, action):
    """
    Apply an action to transform the state.
    
    Args:
        state: Current state (set of fluent strings)
        action: Action dictionary (same format as above)
    
    Returns:
        new_state: A NEW set representing the state after the action
                   (don't modify the original state!)
    
    The STRIPS assumption:
        new_state = (state - delete_list) ∪ add_list
    
    Example:
        state = {"Holding(A)", "Clear(B)", "OnTable(B)"}
        # After Stack(A,B):
        # Remove: Holding(A), Clear(B)
        # Add: On(A,B), Clear(A), ArmEmpty
        # Result: {"OnTable(B)", "On(A,B)", "Clear(A)", "ArmEmpty"}
    """
    new_state = state.copy()

    if is_applicable(state, action): 
        new_state = new_state.difference(action['delete_list'])
        new_state = new_state.union(action['add_list'])
        return new_state

def goal_satisfied(state, goal):
    """
    Check if the goal is satisfied in the current state.
    
    Args:
        state: Current state (set of fluents)
        goal: Set of fluents that must ALL be true
    
    Returns:
        bool: True if all goal fluents are in state
    
    Example:
        state = {"On(A,B)", "OnTable(B)", "Clear(A)"}
        goal = {"On(A,B)"}
        goal_satisfied(state, goal)  # Returns True
    """
    return goal.issubset(state)

def get_applicable_actions(state, actions):
    """
    Get all actions that can be applied in the current state.
    
    Args:
        state: Current state (set of fluents)
        actions: List of all action dictionaries
    
    Returns:
        list: Actions whose preconditions are satisfied
    
    Example:
        # If state has ArmEmpty, Clear(A), OnTable(A), Clear(B), OnTable(B)
        # Then Pick-up(A) and Pick-up(B) are applicable
    """
    return [a for a in actions if is_applicable(state, a)]

def goal_count_heuristic(state, goal):
    """
    Estimate distance to goal by counting unsatisfied goal facts.
    
    Args:
        state: Current state (set of fluents)
        goal: Goal condition (set of fluents)
    
    Returns:
        int: Number of goal facts NOT in the current state
    
    Example:
        state = {"On(A,B)", "OnTable(B)"}
        goal = {"On(A,B)", "On(B,C)", "OnTable(C)"}
        # On(A,B) is satisfied, but On(B,C) and OnTable(C) are not
        # Heuristic value = 2
    """
    return len(goal - state)

import re

def match_entity(s): 
    match s: 
        case 'LaunchVehicle':
            entity ='🚀'
        case 'Spacecraft':
            entity = '🛸'
        case 'Lander': 
            entity = '🪂'
        case 'FuelCell': 
            entity = '🔋'
        case 'Crew': 
            entity = '👩‍✈️'
        case _: 
            raise ValueError(f"No entity mapping for {entity} defined!")

    return entity 

def render_state(state): 
    """
    Helper to visualize the current state

    Args: 
        state: 0 or more fluents (as a list) to be rendered
    """
    on = {
        'Earth':[],
        'LaunchVehicle':[],
        'Spacecraft':[], 
        'Lander':[],
        'Moon': []
    }
    orbit = {
        'Earth':[],
        'Moon': []
    }

    for s in state: 
        m = re.match(r"On\((\w+),(\w+)\)", s)
        if m: 
            on[m[1]].append(match_entity(m[2]))
            continue 

        m = re.match(r"Orbit\((\w+),(\w+)\)", s)
        if m: 
            orbit[m[1]].append(match_entity(m[2]))
            continue 
    
    print("==[ On ]===")
    for location, entities in on.items(): 
        glyphs = ''.join([e for e in entities])
        print(f"\t{location}: {glyphs}")
    
    print("==[ Orbit ]===")
    for location, entities in orbit.items(): 
        glyphs = ''.join([e for e in entities])
        print(f"\t{location}: {glyphs}")

def forward_search(initial_state, goal, actions, log=False, glyphs=True):
    """
    Find a plan using BFS.
    
    Args:
        initial_state: Starting state (set of fluents)
        goal: Goal condition (set of fluents that must be true)
        actions: List of all possible action dictionaries
    
    Returns:
        tuple: (plan, explored_count)
               - plan: List of action names, or None if no plan exists
               - explored_count: Number of states explored
    
    Algorithm:
        1. Initialize queue with (initial_state, empty_plan)
        2. Initialize visited set with initial_state
        3. While queue not empty:
           a. Dequeue (current_state, current_plan)
           b. If goal satisfied: return plan
           c. For each applicable action:
              - Compute successor state
              - If not visited: add to queue and visited
        4. Return None (no plan found)
    
    IMPORTANT: Convert states to frozenset() before adding to visited set
               (regular sets cannot be added to sets or used as dict keys)
    """
    explored = 0
    
    # queue holds tuples of (state, list_of_action_names_so_far)
    queue = [ (initial_state, []) ]
    
    # Track visited states (using frozenset since regular sets aren't hashable)
    visited = {frozenset(initial_state)}
    
    # While queue is not empty:
    #   1. Dequeue the first item: state, plan = queue.pop(0)
    #   2. Increment explored counter
    #   3. Check if goal is satisfied - if so, return (plan, explored)
    #   4. Get all applicable actions using get_applicable_actions()
    #   5. For each applicable action:
    #      - Apply it to get the new state using apply_action()
    #      - If frozenset(new_state) not in visited:
    #        - Add frozenset(new_state) to visited
    #        - Enqueue (new_state, plan + [action['name']])
    
    while queue != []:         
        state, plan = queue.pop(0) 
        explored += 1
        if glyphs: 
            render_state(state)
        
        if log: 
            print(f"@ {state}")
        
        if goal_satisfied(state, goal): 
            return plan, explored 
        
        applicable_actions = get_applicable_actions(state, actions)
        for action in applicable_actions: 
            
            if log: 
                print(f"--> {action['name']}\n   == {action['preconditions']}\n    + {action['add_list']}\n    - {action['delete_list']})")
                
            reachable_state = apply_action(state, action)
            
            if not frozenset(reachable_state) in visited: 
                visited.add(frozenset(reachable_state))
                plan.append(action['name'])
                queue.append((reachable_state, plan))

    return None, explored  # No plan found

def heuristic_search(initial_state, goal, actions):
    """
    Find a plan using A*-like search with goal-count heuristic.
    
    Args:
        initial_state: Starting state (set of fluents)
        goal: Goal condition (set of fluents)
        actions: List of all possible action dictionaries
    
    Returns:
        tuple: (plan, explored_count)
    
    Algorithm:
        1. Initialize priority queue with (f, counter, g, state, plan)
           where f = g + h, g = 0, h = heuristic(initial_state)
        2. Initialize visited set
        3. While queue not empty:
           a. Pop state with lowest f value
           b. Skip if already visited (we might add duplicates)
           c. Mark as visited, increment explored
           d. If goal satisfied: return plan
           e. For each applicable action:
              - Compute successor state
              - If not visited: compute f = g+1 + h(successor), add to queue
        4. Return None if no plan found
    
    Note: We use a counter as tie-breaker since sets aren't comparable.
    """
    explored = 0
    counter = 0  # Tie-breaker for priority queue
    
    h_initial = goal_count_heuristic(initial_state, goal)
    
    # Priority queue: (f_score, counter, g_score, state, plan)
    # counter is used to break ties (avoids comparing states directly)
    # NOTE: for the ignorant (me) heapq does a L-to-R comparison on the tuples here to determine ordering, 
    # this will result in the top-most item (returned by heappop(), e.g) being the maximum value of 
    # our heuristic, w/ aforementioned counter swinging into action to drive the lowest value when 
    # f-value is identical
    pq = []

    # NOTE: F = heuristic + path_cost, but the latter is 0 to start so we simply init f == h_initial 
    heapq.heappush(pq, (h_initial, counter, 0, initial_state, []))  
    counter += 1
    
    # Visited set for states we've fully processed
    visited = set()

    # While priority queue not empty:
    #   1. Pop (f, _, g, state, plan) = heapq.heappop(pq)
    #   2. Convert state to frozenset for hashing
    #   3. Skip if already in visited (continue to next iteration)
    #   4. Add to visited, increment explored
    #   5. If goal_satisfied(state, goal), return (plan, explored)
    #   6. For each action in get_applicable_actions(state, actions):
    #      - new_state = apply_action(state, action)
    #      - If frozenset(new_state) not in visited:
    #        - h = goal_count_heuristic(new_state, goal)
    #        - new_f = (g + 1) + h
    #        - heapq.heappush(pq, (new_f, counter, g+1, new_state, plan + [action['name']]))
    #        - counter += 1
    
    while len(pq) > 0: 
        
        # The total cost for the states in the queue is used by the heap to sort internally, the 
        # memorialized f-value has no further utility. Same for the counter value. 
        (_, _, g, state, plan) = heapq.heappop(pq)
        
        state = frozenset(state)
        if state in visited: 
            continue 
        
        visited.add(state)
        explored += 1

        if goal_satisfied(state, goal): 
            return (plan, explored)
        
        applicable_actions = get_applicable_actions(state, actions)
        for action in applicable_actions: 
            reachable_state = apply_action(state, action) 
            if not frozenset(reachable_state) in visited: 
                h = goal_count_heuristic(reachable_state, goal)
                f = (g + 1) + h 
                heapq.heappush(pq, (f, counter, g+1, reachable_state, plan + [action['name']]))
                counter +=1 
    
    return None, explored  # No plan found

# Main 
def main(): 
    state = {"On(Earth,LaunchVehicle)", "Empty(LaunchVehicle)", "On(Earth,Spacecraft)", "On(Earth,Lander)", "On(Earth,Crew)", "Orbit(Earth,FuelCell)"}
    goal = {"On(Moon,Lander)", "On(Lander,Crew)"}

    #TODO: the search ends prematurely, must have a sequence screwed up somewhere
    plan, explored = forward_search(state, goal, actions)
    print(f"Forward search explored {explored} states, optimal plan: ", plan)

    #TODO: think about what heuristic would be useful but not overestimate -- shortest path (i think)
    plan, explored = heuristic_search(state, goal, actions)
    print(f"Heuristic search explored {explored} states, optimal plan: ", plan)

if __name__ == "__main__":
    main()