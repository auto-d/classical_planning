# Domain Definition 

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

# Planner 

# ============================================================
# STEP 2: Implement the new functions for forward search
# ============================================================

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

# ============================================================
# STEP 3: Implement the forward search algorithm
# ============================================================

def forward_search(initial_state, goal, actions):
    """
    Find a plan using BFS forward search.
    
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

        if goal_satisfied(state, goal): 
            return plan, explored 
        
        applicable_actions = get_applicable_actions(state, actions)
        for action in applicable_actions: 
            reachable_state = apply_action(state, action)
            if not frozenset(reachable_state) in visited: 
                visited.add(frozenset(reachable_state))
                plan.append(action['name'])
                queue.append((reachable_state, plan))

    return None, explored  # No plan found

# Main 
def main(): 
    state = {"Holding(A)", "Clear(B)", "OnTable(B)"}
    actions = [
        {
            'name': 'Stack(A,B)',
            'preconditions': {"Holding(A)", "Clear(B)"},
            'add_list': {"On(A,B)", "Clear(A)", "ArmEmpty"},
            'delete_list': {"Holding(A)", "Clear(B)"}
        },
        {
            'name': 'Stack(B,C)',
            'preconditions': {"Holding(B)", "Clear(C)"},
            'add_list': {"On(B,C)", "Clear(B)", "ArmEmpty"},
            'delete_list': {"Holding(B)", "Clear(C)"}
        },
    ]
    goal = {"On(B,C)"}

    forward_search(state, goal, actions)

if __name__ == "__main__":
    main()