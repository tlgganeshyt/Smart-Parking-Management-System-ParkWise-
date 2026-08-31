import asyncio
import sys
import logging
import random
from datetime import datetime, timezone, timedelta
from sqlalchemy import func, select

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from app.database.session import AsyncSessionLocal
from app.models.lot import ParkingLot
from app.models.slot import ParkingSlot
from app.models.zone import ParkingZone
from app.models.allocation import ParkingAllocation

logger = logging.getLogger('uvicorn')

# 10 Standard Zones
ZONES_DATA = [
    {"id": "zone_downtown_core", "name": "Downtown Core", "priority_level": 5, "average_price": 1.2, "notes": "Highly congested business and commercial center"},
    {"id": "zone_office_district", "name": "Office District", "priority_level": 4, "average_price": 0.8, "notes": "Tech parks and corporate office hubs"},
    {"id": "zone_mall_district", "name": "Mall District", "priority_level": 3, "average_price": 0.7, "notes": "Shopping complexes and retail centers"},
    {"id": "zone_hospital_zone", "name": "Hospital Zone", "priority_level": 5, "average_price": 0.5, "notes": "Emergency medical centers and surrounding parking"},
    {"id": "zone_airport_zone", "name": "Airport Zone", "priority_level": 5, "average_price": 1.8, "notes": "Airport terminals and long-term travel bays"},
    {"id": "zone_university_zone", "name": "University Zone", "priority_level": 2, "average_price": 0.4, "notes": "Academic campuses and student parking areas"},
    {"id": "zone_residential_zone", "name": "Residential Zone", "priority_level": 1, "average_price": 0.3, "notes": "Neighborhood clusters and local housing blocks"},
    {"id": "zone_event_zone", "name": "Event Zone", "priority_level": 4, "average_price": 1.0, "notes": "Stadiums, exhibition grounds, and event halls"},
    {"id": "zone_transit_hub", "name": "Transit Hub", "priority_level": 4, "average_price": 0.6, "notes": "Metro stations, railway terminals, and bus stands"},
    {"id": "zone_shopping_corridor", "name": "Shopping Corridor", "priority_level": 3, "average_price": 0.5, "notes": "Local markets and high street shopping strips"}
]

# Comprehensive mapping of all 28 States and 8 Union Territories in India to multiple real cities
INDIA_GEOGRAPHY = {
    # 28 States
    "Andhra Pradesh": ["Visakhapatnam", "Vijayawada", "Guntur", "Tirupati"],
    "Arunachal Pradesh": ["Itanagar", "Pasighat", "Naharlagun"],
    "Assam": ["Guwahati", "Dibrugarh", "Silchar", "Jorhat"],
    "Bihar": ["Patna", "Gaya", "Bhagalpur", "Muzaffarpur"],
    "Chhattisgarh": ["Raipur", "Bilaspur", "Bhilai"],
    "Goa": ["Panaji", "Margao", "Mapusa"],
    "Gujarat": ["Ahmedabad", "Surat", "Vadodara", "Rajkot"],
    "Haryana": ["Gurugram", "Faridabad", "Panipat", "Ambala"],
    "Himachal Pradesh": ["Shimla", "Dharamshala", "Solan", "Manali"],
    "Jharkhand": ["Ranchi", "Jamshedpur", "Dhanbad", "Bokaro"],
    "Karnataka": ["Bengaluru", "Mysuru", "Mangaluru", "Hubballi", "Belagavi"],
    "Kerala": ["Thiruvananthapuram", "Kochi", "Kozhikode", "Thrissur"],
    "Madhya Pradesh": ["Bhopal", "Indore", "Gwalior", "Jabalpur"],
    "Maharashtra": ["Mumbai", "Pune", "Nagpur", "Nashik", "Thane", "Aurangabad"],
    "Manipur": ["Imphal", "Thoubal", "Kakching"],
    "Meghalaya": ["Shillong", "Tura", "Jowai"],
    "Mizoram": ["Aizawl", "Lunglei", "Champhai"],
    "Nagaland": ["Kohima", "Dimapur", "Mokokchung"],
    "Odisha": ["Bhubaneswar", "Cuttack", "Rourkela", "Sambalpur"],
    "Punjab": ["Amritsar", "Ludhiana", "Jalandhar", "Patiala"],
    "Rajasthan": ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer"],
    "Sikkim": ["Gangtok", "Namchi", "Gyalshing"],
    "Tamil Nadu": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli", "Salem"],
    "Telangana": ["Hyderabad", "Warangal", "Nizamabad", "Karimnagar"],
    "Tripura": ["Agartala", "Dharmanagar", "Udaipur-Tripura"],
    "Uttar Pradesh": ["Lucknow", "Kanpur", "Noida", "Varanasi", "Agra", "Prayagraj"],
    "Uttarakhand": ["Dehradun", "Haridwar", "Haldwani", "Roorkee"],
    "West Bengal": ["Kolkata", "Howrah", "Durgapur", "Asansol", "Siliguri", "Kharagpur"],

    # 8 Union Territories
    "Andaman and Nicobar Islands": ["Port Blair", "Bamboo Flat"],
    "Chandigarh": ["Chandigarh Sector 17", "Chandigarh Sector 35"],
    "Dadra and Nagar Haveli and Daman and Diu": ["Daman", "Silvassa", "Diu"],
    "Delhi": ["New Delhi", "Dwarka", "Rohini", "Connaught Place"],
    "Jammu & Kashmir": ["Srinagar", "Jammu", "Anantnag"],
    "Ladakh": ["Leh", "Kargil"],
    "Lakshadweep": ["Kavaratti", "Agatti", "Minicoy"],
    "Puducherry": ["Puducherry", "Karaikal", "Ozhukarai"]
}

# Coordinate centroids for all defined cities
CITY_COORDS = {
    "Visakhapatnam": (17.6868, 83.2185), "Vijayawada": (16.5062, 80.6480), "Guntur": (16.3067, 80.4365), "Tirupati": (13.6288, 79.4192),
    "Itanagar": (27.0844, 93.6053), "Pasighat": (28.0619, 95.3262), "Naharlagun": (27.1000, 93.6900),
    "Guwahati": (26.1445, 91.7362), "Dibrugarh": (27.4728, 94.9120), "Silchar": (24.8333, 92.7789), "Jorhat": (26.7509, 94.2037),
    "Patna": (25.5941, 85.1376), "Gaya": (24.7955, 85.0002), "Bhagalpur": (25.2425, 87.0149), "Muzaffarpur": (26.1209, 85.3647),
    "Raipur": (21.2514, 81.6296), "Bilaspur": (22.0790, 82.1391), "Bhilai": (21.1938, 81.3509),
    "Panaji": (15.4909, 73.8278), "Margao": (15.2736, 73.9582), "Mapusa": (15.5937, 73.8135),
    "Ahmedabad": (23.0225, 72.5714), "Surat": (21.1702, 72.8311), "Vadodara": (22.3072, 73.1812), "Rajkot": (22.3039, 70.8022),
    "Gurugram": (28.4595, 77.0266), "Faridabad": (28.4089, 77.3178), "Panipat": (29.3909, 76.9635), "Ambala": (30.3752, 76.7821),
    "Shimla": (31.1048, 77.1734), "Dharamshala": (32.2190, 76.3234), "Solan": (30.9045, 77.0967), "Manali": (32.2396, 77.1887),
    "Ranchi": (23.3441, 85.3096), "Jamshedpur": (22.8046, 86.2029), "Dhanbad": (23.7957, 86.4304), "Bokaro": (23.6693, 86.1511),
    "Bengaluru": (12.9716, 77.5946), "Mysuru": (12.2958, 76.6394), "Mangaluru": (12.9141, 74.8560), "Hubballi": (15.3647, 75.1240), "Belagavi": (15.8497, 74.4977),
    "Thiruvananthapuram": (8.5241, 76.9366), "Kochi": (9.9312, 76.2673), "Kozhikode": (11.2588, 75.7804), "Thrissur": (10.5276, 76.2144),
    "Bhopal": (23.2599, 77.4126), "Indore": (22.7196, 75.8577), "Gwalior": (26.2183, 78.1828), "Jabalpur": (23.1686, 79.9335),
    "Mumbai": (19.0760, 72.8777), "Pune": (18.5204, 73.8567), "Nagpur": (21.1458, 79.0882), "Nashik": (19.9975, 73.7898), "Thane": (19.2183, 72.9781), "Aurangabad": (19.8762, 75.3433),
    "Imphal": (24.8170, 93.9368), "Thoubal": (24.6333, 94.0167), "Kakching": (24.4833, 93.9833),
    "Shillong": (25.5788, 91.8831), "Tura": (25.5138, 90.2200), "Jowai": (25.4333, 92.2000),
    "Aizawl": (23.7271, 92.7176), "Lunglei": (22.8671, 92.7654), "Champhai": (23.4557, 93.3276),
    "Kohima": (25.6751, 94.1086), "Dimapur": (25.9064, 93.7271), "Mokokchung": (26.3262, 94.5152),
    "Bhubaneswar": (20.2961, 85.8245), "Cuttack": (20.4625, 85.8830), "Rourkela": (22.2604, 84.8536), "Sambalpur": (21.4669, 83.9812),
    "Amritsar": (31.6340, 74.8723), "Ludhiana": (30.9010, 75.8573), "Jalandhar": (31.3260, 75.5762), "Patiala": (30.3398, 76.3869),
    "Jaipur": (26.9124, 75.7873), "Jodhpur": (26.2389, 73.0243), "Udaipur": (24.5854, 73.7125), "Kota": (25.2138, 75.8648), "Ajmer": (26.4499, 74.6399),
    "Gangtok": (27.3314, 88.6138), "Namchi": (27.1682, 88.3529), "Gyalshing": (27.2882, 88.2718),
    "Chennai": (13.0827, 80.2707), "Coimbatore": (11.0168, 76.9558), "Madurai": (9.9252, 78.1198), "Tiruchirappalli": (10.7905, 78.7047), "Salem": (11.6643, 78.1460),
    "Hyderabad": (17.3850, 78.4867), "Warangal": (17.9784, 79.5941), "Nizamabad": (18.6725, 78.0941), "Karimnagar": (18.4386, 79.1288),
    "Agartala": (23.8315, 91.2868), "Dharmanagar": (24.3667, 92.1667), "Udaipur-Tripura": (23.5333, 91.4833),
    "Lucknow": (26.8467, 80.9462), "Kanpur": (26.4499, 80.3319), "Noida": (28.5355, 77.3910), "Varanasi": (25.3176, 82.9739), "Agra": (27.1767, 78.0081), "Prayagraj": (25.4358, 81.8463),
    "Dehradun": (30.3165, 78.0322), "Haridwar": (29.9457, 78.1642), "Haldwani": (29.2189, 79.5126), "Roorkee": (29.8543, 77.8880),
    "Kolkata": (22.5726, 88.3639), "Howrah": (22.5958, 88.2636), "Durgapur": (23.5204, 87.3119), "Siliguri": (26.7271, 88.3953), "Asansol": (23.6740, 86.9520), "Kharagpur": (22.3302, 87.3237),
    
    # UTs
    "Port Blair": (11.6234, 92.7265), "Bamboo Flat": (11.7000, 92.7167),
    "Chandigarh Sector 17": (30.7410, 76.7820), "Chandigarh Sector 35": (30.7250, 76.7580),
    "Daman": (20.4005, 72.8638), "Silvassa": (20.2766, 73.0083), "Diu": (20.7144, 70.9822),
    "New Delhi": (28.6139, 77.2090), "Dwarka": (28.5889, 77.0583), "Rohini": (28.7167, 77.1167), "Connaught Place": (28.6304, 77.2177),
    "Srinagar": (34.0837, 74.7973), "Jammu": (32.7266, 74.8570), "Anantnag": (33.7311, 75.1481),
    "Leh": (34.1526, 77.5771), "Kargil": (34.5539, 76.1349),
    "Kavaratti": (10.5667, 72.6417), "Agatti": (10.8428, 72.1869), "Minicoy": (8.2833, 73.0500),
    "Puducherry": (11.9416, 79.8083), "Karaikal": (10.9254, 79.8380), "Ozhukarai": (11.9500, 79.7833)
}

# Distribute slot types based on sizes
def generate_slots_for_lot(lot_id: str, capacity: int) -> list[dict]:
    # Allocating sizes:
    # 5% VIP, 10% EV, 5% Handicap, 5% Reserved, 5% Staff, 10% Motorcycle, 5% Loading Zone, remainder Regular
    vip_count = max(1, int(capacity * 0.05))
    ev_count = max(2, int(capacity * 0.10))
    handicap_count = max(1, int(capacity * 0.05))
    reserved_count = max(1, int(capacity * 0.05))
    staff_count = max(1, int(capacity * 0.05))
    moto_count = max(2, int(capacity * 0.10))
    load_count = max(1, int(capacity * 0.05))
    reg_count = capacity - (vip_count + ev_count + handicap_count + reserved_count + staff_count + moto_count + load_count)
    
    slots = []
    idx = 1
    
    # VIP Slots
    for i in range(1, vip_count + 1):
        slots.append({
            "id": f"{lot_id}_SL_{idx:04d}",
            "lot_id": lot_id,
            "slot_code": f"VIP-{i:02d}",
            "slot_type": "VIP",
            "is_occupied": random.random() < 0.6,
            "is_reserved": True,
            "is_ev_enabled": False,
            "is_accessible": False,
            "is_active": True
        })
        idx += 1
        
    # EV Slots
    for i in range(1, ev_count + 1):
        slots.append({
            "id": f"{lot_id}_SL_{idx:04d}",
            "lot_id": lot_id,
            "slot_code": f"EV-{i:02d}",
            "slot_type": "EV",
            "is_occupied": random.random() < 0.4,
            "is_reserved": False,
            "is_ev_enabled": True,
            "is_accessible": False,
            "is_active": True
        })
        idx += 1
        
    # Handicap Slots
    for i in range(1, handicap_count + 1):
        slots.append({
            "id": f"{lot_id}_SL_{idx:04d}",
            "lot_id": lot_id,
            "slot_code": f"H-{i:02d}",
            "slot_type": "Handicap",
            "is_occupied": random.random() < 0.3,
            "is_reserved": False,
            "is_ev_enabled": False,
            "is_accessible": True,
            "is_active": True
        })
        idx += 1
        
    # Reserved Slots
    for i in range(1, reserved_count + 1):
        slots.append({
            "id": f"{lot_id}_SL_{idx:04d}",
            "lot_id": lot_id,
            "slot_code": f"RES-{i:02d}",
            "slot_type": "Reserved",
            "is_occupied": random.random() < 0.5,
            "is_reserved": True,
            "is_ev_enabled": False,
            "is_accessible": False,
            "is_active": True
        })
        idx += 1
        
    # Staff Slots
    for i in range(1, staff_count + 1):
        slots.append({
            "id": f"{lot_id}_SL_{idx:04d}",
            "lot_id": lot_id,
            "slot_code": f"STF-{i:02d}",
            "slot_type": "Staff",
            "is_occupied": random.random() < 0.5,
            "is_reserved": True,
            "is_ev_enabled": False,
            "is_accessible": False,
            "is_active": True
        })
        idx += 1
        
    # Motorcycle Slots
    for i in range(1, moto_count + 1):
        slots.append({
            "id": f"{lot_id}_SL_{idx:04d}",
            "lot_id": lot_id,
            "slot_code": f"M-{i:02d}",
            "slot_type": "Motorcycle",
            "is_occupied": random.random() < 0.5,
            "is_reserved": False,
            "is_ev_enabled": False,
            "is_accessible": False,
            "is_active": True
        })
        idx += 1
        
    # Loading Zone Slots
    for i in range(1, load_count + 1):
        slots.append({
            "id": f"{lot_id}_SL_{idx:04d}",
            "lot_id": lot_id,
            "slot_code": f"L-{i:02d}",
            "slot_type": "Loading Zone",
            "is_occupied": random.random() < 0.7,
            "is_reserved": False,
            "is_ev_enabled": False,
            "is_accessible": False,
            "is_active": True
        })
        idx += 1
        
    # Regular Slots (divided into rows A, B, C...)
    row_size = 50
    for i in range(1, reg_count + 1):
        row_char = chr(65 + ((i - 1) // row_size))
        num_in_row = ((i - 1) % row_size) + 1
        slots.append({
            "id": f"{lot_id}_SL_{idx:04d}",
            "lot_id": lot_id,
            "slot_code": f"{row_char}-{num_in_row:03d}",
            "slot_type": "Regular",
            "is_occupied": random.random() < 0.6,
            "is_reserved": False,
            "is_ev_enabled": False,
            "is_accessible": False,
            "is_active": True
        })
        idx += 1
        
    return slots

async def seed_db() -> None:
    # 1. Open Session and check lots
    async with AsyncSessionLocal() as session:
        try:
            logger.info("Checking parking data...")
            result = await session.execute(select(func.count(ParkingLot.id)))
            lot_count = result.scalar() or 0
            logger.info(f"Parking lots found: {lot_count}")
            
            if lot_count > 0:
                logger.info("Database already seeded. Skipping seed process.")
                return
        except Exception as e:
            logger.error(f"Error checking parking data: {e}")
            raise

    logger.info("Running initial Indian dataset seed...")

    async with AsyncSessionLocal() as session:
        try:
            # 1. Seed Parking Zones
            for zone_data in ZONES_DATA:
                zone = ParkingZone(
                    id=zone_data["id"],
                    name=zone_data["name"],
                    city="All India",
                    region="IN",
                    priority_level=zone_data["priority_level"],
                    average_price=zone_data["average_price"],
                    notes=zone_data["notes"]
                )
                session.add(zone)
            await session.flush()

            # Generate programmatically for every State & UT
            lots_count = 0
            lots_list = []
            
            for state_name, city_list in INDIA_GEOGRAPHY.items():
                for city_name in city_list:
                    base_lat, base_lng = CITY_COORDS.get(city_name, (20.5937, 78.9629))
                    
                    selected_zones = ["zone_downtown_core", "zone_shopping_corridor"]
                    if "Kolkata" in city_name or "Mumbai" in city_name or "Bengaluru" in city_name:
                        selected_zones = ["zone_downtown_core", "zone_office_district"]
                    elif "Airport" in city_name:
                        selected_zones = ["zone_airport_zone", "zone_transit_hub"]

                    for zone_id in selected_zones:
                        for suffix in ["A", "B"]:
                            lots_count += 1
                            lot_id = f"PK-{state_name[:2].upper()}-{city_name[:3].upper()}-{lots_count:04d}"
                            
                            offset_lat = base_lat + random.uniform(-0.012, 0.012)
                            offset_lng = base_lng + random.uniform(-0.012, 0.012)
                            
                            # Small (50), Medium (100), Large (150) capacity
                            if lots_count % 3 == 0:
                                capacity = 150
                            elif lots_count % 2 == 0:
                                capacity = 100
                            else:
                                capacity = 50
                                
                            covered_open = random.choice(["Covered", "Open"])
                            parking_type = "garage" if covered_open == "Covered" else "surface"
                            price = random.choice([0.3, 0.4, 0.5, 0.6, 0.8, 1.0]) # ₹25 to ₹83
                            security = round(random.uniform(3.8, 4.9), 1)
                            
                            pincode = f"{random.randint(11, 79)}{random.randint(100, 999)}"
                            district = city_name
                            
                            lot = ParkingLot(
                                id=lot_id,
                                name=f"{city_name} {zone_id.replace('zone_', '').replace('_', ' ').title()} Lot {suffix}",
                                address=f"Area {suffix}, {city_name}, {state_name} - {pincode}",
                                latitude=offset_lat,
                                longitude=offset_lng,
                                capacity=capacity,
                                parking_zone_id=zone_id,
                                parking_type=parking_type,
                                price_per_hour=price,
                                city=city_name,
                                district=district,
                                state=state_name,
                                pin_code=pincode,
                                covered_open=covered_open,
                                security_rating=security,
                                weather_compatibility="All Weather",
                                popular_landmarks=f"Local market, High street square"
                            )
                            session.add(lot)
                            lots_list.append(lot)
            
            await session.flush()

            # 2. Bulk Generate slots
            logger.info("Generating layout slots for facilities...")
            all_slots_data = []
            for lot in lots_list:
                lot_slots = generate_slots_for_lot(lot.id, lot.capacity)
                all_slots_data.extend(lot_slots)

            # Insert in chunks to optimize
            chunk_size = 5000
            for i in range(0, len(all_slots_data), chunk_size):
                chunk = all_slots_data[i:i+chunk_size]
                # Map to models
                slot_objs = [ParkingSlot(**s) for s in chunk]
                session.add_all(slot_objs)
                await session.flush()
                logger.info(f"Seeded {i + len(chunk)} / {len(all_slots_data)} slots...")

            # 3. Seed 550+ Historical Allocations (Task 6)
            logger.info("Generating 550+ historical parking allocations...")
            indian_owners = ["Aarav Sharma", "Aditya Patel", "Rahul Verma", "Neha Gupta", "Priya Singh", 
                             "Amit Kumar", "Vikram Rathore", "Siddharth Malhotra", "Ananya Iyer", "Rohan Joshi",
                             "Deepak Reddy", "Karan Johar", "Arjun Kapoor", "Sanjay Dutt", "Vijay Mallya",
                             "Kabir Mehta", "Anish Goel", "Meera Nair", "Riya Sen", "Divya Teja"]
            
            allocations_to_create = []
            for idx in range(1, 570):
                # Pick a random slot
                random_slot = random.choice(all_slots_data)
                
                days_ago = random.randint(1, 30)
                hour_start = random.randint(8, 22)
                minute_start = random.randint(0, 59)
                
                allocated_at = datetime.now(timezone.utc) - timedelta(days=days_ago)
                allocated_at = allocated_at.replace(hour=hour_start, minute=minute_start, second=0, microsecond=0)
                
                status = random.choice(["completed", "completed", "completed", "cancelled", "completed"])
                if status == "completed":
                    duration_hours = random.uniform(0.5, 6.0)
                    released_at = allocated_at + timedelta(hours=duration_hours)
                else:
                    released_at = None
                
                # License plates (e.g. DL-3C-A-1234, MH-12-AB-9876)
                state_prefix = random_slot["id"].split("-")[1][:2]
                license_plate = f"{state_prefix}-{random.randint(1, 99):02d}-{random.choice('ABCDEFGHJKLMNPQRSTUVWXYZ')}{random.choice('ABCDEFGHJKLMNPQRSTUVWXYZ')}-{random.randint(1000, 9999)}"
                
                # Deterministic link or user context
                user_id = f"usr_seed_{random.randint(1, 5)}"
                
                alloc_id = f"alc_hist_{idx:04d}"
                alloc_obj = ParkingAllocation(
                    id=alloc_id,
                    slot_id=random_slot["id"],
                    user_id=user_id,
                    license_plate=license_plate,
                    allocated_at=allocated_at,
                    released_at=released_at,
                    status=status,
                    is_active=False
                )
                allocations_to_create.append(alloc_obj)

            # Bulk add allocations
            session.add_all(allocations_to_create)
            await session.commit()
            
            logger.info("Successfully seeded database with Indian smart parking network:")
            logger.info(f"  {len(ZONES_DATA)} zones")
            logger.info(f"  {lots_count} parking lots (Small/Medium/Large)")
            logger.info(f"  {len(all_slots_data)} active slots generated")
            logger.info(f"  {len(allocations_to_create)} historical parking sessions seeded")

        except Exception as e:
            logger.error(f"Database seeding failed: {e}")
            await session.rollback()
            raise

if __name__ == '__main__':
    asyncio.run(seed_db())
