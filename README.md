# Classical Planning - Terraforming the Moon

## Part 1 - Planning Scenario



### Description 
 
![Mission Overview](./mission_cartoon.png)

We consider a very unscientific, high-level lunar terraforming scenario. This scenario begins with mission components and a launch vehicle on the Earth's surface and a fuel cell on an orbiting space station. These components must be correctly sequenced and assembled to reach lunar orbit and safely deposit a crewed lander on the Moon's surface to initiate terraforming

**Note**: *Concept is the author's who is regrettably not an aeronautics engineer or celestial physicist. Decomposition of a theoretical lunar mission and generation of above cartoon were however sourced from [chatGPT 5.2 on 7 Feb 2026](https://chatgpt.com/share/6987570e-a270-8004-8fc4-e59994dc81f6).*

### Entities 

Entities that exist in the scenario are listed below: 
- 🌎 **Earth** : The planet on which you are probably reading this
- 🌕 **Moon** : A large spherical ball of dirt that orbits the Earth
- 🚀 **Launch vehicle** : A propulsion and guidance system integrated into a vehicle that delivers a Spacecraft payload into orbit
- 🛸 **Spacecraft** : A space-faring vehicle which is capable of docking and refueling 
- 🪂 **Lander** : A vehicle that descends a lunar orbit to the surface of the Moon 
- 🛰️ **Space station** : A large orbiting habitat and resupply structure that is parked in fixed orbit around the Earth. 
- 👷‍♂️ **Terraformers** : Crew of humans trained in the art of terraforming minor celestial bodies
- 🔋 **Fuel cells** : Space batteries that power our space car

### Goal 

The goal of this scanario is to successfully navigate a series of intermediate states to unlock the successful delivery of a lunar lander to the Moon and initiate terraforming. 

### Rationale for Planning

The trip from the Earth's surface to the Moon is long and arduous. The economics of commercial space flight necessitate use of inexpensive commodity launch vehicles with small payloads to remain profitable. This constraint requires multiple trips to orbit to deliver the (rather heavy) components of our terraforming operation, which are cost prohibitive to lift in one shot. Skilled as our terraformers are, they know less than the author about orbital dynamics. Furthermore, the trip to the moon risks communications breaks due to collisions with space debris, solar flares or occlusion as the earth rotates, necessitating independent decision-making by the on-board mission planner. The resulting graph has a number of cyclical patterns that a reflex agent could explore indefinitely without reaching the goal, hence the need for a proper and potentially exhaustive state search. 

## Part 2 - STRIPS Formalization 

### Planning Vocabulary 

This section documents a formal vocabulary. While simple, the `On` predicate allows for composition of arbitrary parts which grow in complexity given the multiple locations that these composition and decomposition operations can take place. Similarly, `Orbit` is a basic relationship, but meaningfully and nontrivially extends the dimensionality of the planning space. 

Predicates: 
- `On(thing1, thing2)` : Indicates the referenced entity thing1 is on thing2, e.g. `On(Earth, FuelCell)` suggests our fuel cell is on the Earth's surface, and not attached to any other critical components
- `Empty(thing)` : The referenced container thing is empty 
- `Orbit(thing1, thing2)` : Indicates thing2 is orbiting thing 1

### Action Schemas 

Templates that map between states are defined here. Prerequisite fluents are tagged with `=`. Fluents introduced or deleted are tagged with `+` or `-`, respectively. `#` are comment strings.  

```
#
# Load any of our mission components into the launch vehicle
#
    
# Spacecraft
= On(Earth, LaunchVehicle), On(Earth, Spacecraft), Empty(LaunchVehicle)
+ On(LaunchVehicle, Spacecraft)
- On(Earth, Spacecraft), Empty(LaunchVehicle)

# Lander 
= On(Earth, LaunchVehicle), On(Earth, Lander), Empty(LaunchVehicle)
+ On(LaunchVehicle, Lander)
- On(Earth, Lander), Empty(LaunchVehicle)

# Fuel cell
= On(Earth, LaunchVehicle), On(Earth, FuelCell), Empty(LaunchVehicle)
+ On(LaunchVehicle, FuelCell)
- On(Earth, FuelCell), Empty(LaunchVehicle)

# Crew, only if the Spacecraft has already been loaded into lander
= On(LaunchVehicle, Spacecraft), On(Earth, Crew)
+ On(Spacecraft, Crew)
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
= Orbit(Earth, LaunchVehicle), On(LaunchVehicle, Spacecraft) 
+ Orbit(Earth, Spacecraft), Empty(LaunchVehicle)
- On(LaunchVehicle, Spacecraft)

# Unload the lander/terraformer
= Orbit(Earth, LaunchVehicle), On(LaunchVehicle, Lander) 
+ Orbit(Earth, Lander), Empty(LaunchVehicle)
- On(LaunchVehicle, Lander)

# Unload the fuel cell
= Orbit(Earth, LaunchVehicle), On(LaunchVehicle, FuelCell) 
+ Orbit(Earth, FuelCell), Empty(LaunchVehicle)
- On(LaunchVehicle, FuelCell)

# Load the lander into the Spacecraft 
= Orbit(Earth, Spacecraft), Orbit(Earth, Lander) 
+ On(Spacecraft, Lander)
- Orbit(Earth, Lander)

# Fuel the Spacecraft which arrived unfueled
= Orbit(Earth, Spacecraft), Orbit(Earth, FuelCell) 
+ On(Spacecraft, FuelCell)
- Orbit(Earth, FuelCell)

#
# Translunar boost
#
= Orbit(Earth, Spacecraft), On(Spacecraft, FuelCell), On(Spacecraft, Lander), On(Spacecraft, Crew)
+ Orbit(Moon, Spacecraft)
- Orbit(Earth, Spacecraft) 

#
# Conduct landing
# 
= Orbit(Moon, Spacecraft), On(Spacecraft, Lander), On(Spacecraft, Crew)
+ On(Lander, Crew), On(Moon, Lander)
- On(Spacecraft, Lander), On(Spacecraft, Crew)

```

### Example Problem Instance

In this example, we have the bulk of our mission components on Earth, with a fuel cell pre-staged on the space station (in orbit, same thing for our implementation). The planner must prep the launch vehicle and make multiple trips to orbit, pick up the fuel cell, boost & coast to lunar orbit, then drop the terraforming kit after orbiting. 

- Initial state : 
    - On(Earth,LaunchVehicle)
    - On(Earth,Spacecraft)
    - On(Earth,Lander)
    - On(Earth,Crew)
    - Orbit(Earth,FuelCell)

- Goal state : 
    - On(Moon,Lander)
    - On(Lander,Crew)

## Part 3 - Python Implementation 

An implementation is provided in [planner.py](./planner.py). 

### Usage

The tool self-documents with `--help`. 
```
 % python3 planner.py --help 
usage: planner.py [-h] [--heuristic] [--animate] [--log]

Toy lunar mission planner

options:
  -h, --help   show this help message and exit
  --heuristic  Enable heuristic support for planning
  --animate    Animate the planner states
  --log        Log the planner states
```


