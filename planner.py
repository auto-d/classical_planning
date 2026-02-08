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



# Main 
def main(): 
    pass 

if __name__ == "__main__":
    main()