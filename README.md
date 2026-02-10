# Classical Planning - Terraforming the Moon

## Part 1 - Planning Scenario

![Mission Overview](./mission_cartoon.png)

**Note**: Concept is the author's who is regrettably not an aeronautics engineer or celestial physicist. Decomposition of a theoretical lunar mission and associated cartoon shown here sourced from chatGPT 5.2 on 7 Feb 2026 (conversation: https://chatgpt.com/share/6987570e-a270-8004-8fc4-e59994dc81f6). 

### Description 

We consider a very unscientific, high-level lunar terraforming scenario that begins with a spacecraft affixed to a launch vehicle on the Earth's surface which must reach lunar orbit and safely deposit a lander on the Moon's surface to initiate terraforming. 

### Entities 

Entities that exist in the scenario are listed below: 
- Earth : The planet 
- Moon : A large spherical ball of dirt that orbits the Earth
- Launch vehicle : A propulsion and guidance system integrated into a vehicle that delivers a spacecraft payload into orbit
- Spacecraft : A space-faring vehicle which is capable of docking and refueling 
- Lander : A vehicle that descends a lunar orbit to the surface of the Moon 
- Space station : A large orbiting habitat and resupply structure that is parked in fixed orbit around the Earth. 
- Terraformers : Crew of humans trained in the art of terraforming minor celestial bodies
- Fuel cells : Space batteries that power our space car

### Goal 

The goal of this scanario is to successfully navigate a series of intermediate states to unlock the successful delivery of a lunar lander to the Moon an initiate terraforming. 

### Rationale for Planning

The trip from the Earth's surface to the Moon is long and arduous. The economics of commercial space flight necessitate use of inexpensive commodity launch vehicles with small payloads to remain profitable. This constraint requires multiple trips to orbit to deliver the (rather heavy) components of our terraforming operation, which are cost prohibitive to lift in one shot. Skilled as our terraformers are, they know less than the author about orbital dynamics. Furthermore, the trip to the moon risks communications breaks due to space debris, radiation or occlusion as the earth rotates, necessitating independent planning and decision-making by the on-board mission planner. The resulting graph has many different cyclical patterns that a reflex agent could explore indefiniteyl without reaching the goal, hence the need for a proper state search. 

## Part 2 - STRIPS Formalization 

### Planning Vocabulary 

This section documents a formal vocabulary. While simple, the `On` predicate allows for composition of arbitrary parts which grow in complexity given the multiple locations that these compoosition and decomposition operations can take place. Similarly, `Orbit` is a basic relationship, but meaningfully and nontrivially extends the dimensionality of the planning space. 

Predicates: 
- On(thing1, thing2) : Indicates the referenced entity thing1 is on thing2, e.g. `On(Earth, FuelCell)` suggests our fuel cell is on the Earth's surface, and not attached to any other critical components
- Empty(thing) : The referenced container thing is empty 
- Orbit(thing1, thing2) : Indicates thing2 is orbiting thing 1

### Action Schemas 

Templates that map between states are defined here. Prerequisite fluents are tagged with `=`. Fluents introduced or deleted are tagged with `+` or `-`, respectively. `#` are comment strings.  

```
#
# Load any of our mission components into the launch vehicle
#
    
# Spacecraft
= On(Earth, LaunchVehicle), On(Earth, SpaceCraft), Empty(LaunchVehicle)
+ On(LaunchVehicle, SpaceCraft)
- On(Earth, SpaceCraft), Empty(LaunchVehicle)

# Lander 
= On(Earth, LaunchVehicle), On(Earth, Lander), Empty(LaunchVehicle)
+ On(LaunchVehicle, Lander)
- On(Earth, Lander), Empty(LaunchVehicle)

# Fuel cell
= On(Earth, LaunchVehicle), On(Earth, FuelCell), Empty(LaunchVehicle)
+ On(LaunchVehicle, FuelCell)
- On(Earth, FuelCell), Empty(LaunchVehicle)

# Crew, only if the SpaceCraft has already been loaded into lander
= On(LaunchVehicle, SpaceCraft), On(Earth, Crew)
+ On(SpaceCraft, Crew)
- On(Earth, Crew)

#
# Lift a payload to orbit or return 
#

= On(Earth, LaunchVehicle)
+ Orbit(Earth, LaunchVehicle)
- On(Earth, LaunchVehicle)

= Orbit(Earth, LaunchVehicle) 
+ On(Earth, LaunchVehicle) 
- Orbit(Earth, LaunchVehicle)

#
# Transload components, can only be done in orbit where we a subsequent boost to the 
# moon is made possible by the lower gravity context.
# 
# **Note:** we optimize away the docking and transloading of mission components to/from 
# the space station here. We presume once orbit is attained that moving to/from the station 
# is of negligible cost compared to launch or long rocket burn to lunar orbit. I.e. being in 
# orbit is equivalent to being docked at the space station for our planning scenario. 
#

# Unload the space taxi (dock to station)
= Orbit(Earth, LaunchVehicle), On(LaunchVehicle, SpaceCraft) 
+ Orbit(Earth, SpaceCraft), Empty(LaunchVehicle)
- On(LaunchVehicle, SpaceCraft)

# Unload the lander/terraformer
= Orbit(Earth, LaunchVehicle), On(LaunchVehicle, Lander) 
+ Orbit(Earth, Lander), Empty(LaunchVehicle)
- On(LaunchVehicle, Lander)

# Unload the fuel cell
= Orbit(Earth, LaunchVehicle), On(LaunchVehicle, FuelCell) 
+ Orbit(Earth, FuelCell), Empty(LaunchVehicle)
- On(LaunchVehicle, FuelCell)

# Load the lander into the spacecraft 
= Orbit(Earth, SpaceCraft), Orbit(Earth, Lander) 
+ On(SpaceCraft, Lander)
- Orbit(Earth, Lander)

# Fuel the spacecraft which arrived unfueled
= Orbit(Earth, SpaceCraft), Orbit(Earth, FuelCell) 
+ On(SpaceCraft, FuelCell)
- Orbit(Earth, FuelCell)

#
# Translunar boost
#
= Orbit(Earth, SpaceCraft), On(SpaceCraft, FuelCell), On(SpaceCraft, Lander), On(SpaceCraft, Crew)
+ Orbit(Moon, SpaceCraft)
- Orbit(Earth, SpaceCraft) 

#
# Conduct landing
# 
= Orbit(Moon, SpaceCraft), On(SpaceCraft, Lander), On(SpaceCraft, Crew)
+ On(Lander, Crew), On(Moon, Lander)
- On(SpaceCraft, Lander), On(SpaceCraft, Crew)

```

### Example Problem Instance

In this example, we have the bulk of our mission components on Earth, with a fuel cell pre-staged on the space station (in orbit, same thing for our implementation). The planner must prep the launch vehicle and make multiple trips to orbit, pick up the fuel cell, boost & coast to lunar orbit, then drop the terraforming kit after orbiting. 

- Initial state : 
    - On(Earth,LaunchVehicle)
    - On(Earth,SpaceCraft)
    - On(Earth,Lander)
    - On(Earth,Crew)
    - Orbit(Earth,FuelCell)

- Goal state : 
    - On(Moon,Lander)
    - On(Lander,Crew)

## Part 3 - Python Implementation 

