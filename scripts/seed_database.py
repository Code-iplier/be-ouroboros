#!/usr/bin/env python3
"""Seed database with realistic engineering college data."""

import asyncio
import uuid as _uuid

from app.core.database import PoolConfig, close_pool, create_pool, get_pool
from app.core.logging import get_logger, setup_logging
from app.security.password_util import hash_password

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

INSTITUTIONS = [
    {
        "name": "Indian Institute of Technology Bombay",
        "acronym": "IIT-B",
        "state_id": "s12",
        "district": "Mumbai",
        "city": "Mumbai",
        "established_year": 1958,
        "college_type": "Government",
        "website": "https://www.iitb.ac.in",
        "affiliation": "Deemed University",
        "university_name": "Indian Institute of Technology Bombay",
        "placement_rate": 99.5,
        "average_package": 28.5,
        "student_count": 7000,
        "faculty_count": 500,
    },
    {
        "name": "Indian Institute of Technology Delhi",
        "acronym": "IIT-D",
        "state_id": "s4",
        "district": "South Delhi",
        "city": "New Delhi",
        "established_year": 1961,
        "college_type": "Government",
        "website": "https://www.iitd.ac.in",
        "affiliation": "Deemed University",
        "university_name": "Indian Institute of Technology Delhi",
        "placement_rate": 99.0,
        "average_package": 26.0,
        "student_count": 6500,
        "faculty_count": 480,
    },
    {
        "name": "Indian Institute of Technology Madras",
        "acronym": "IIT-M",
        "state_id": "s23",
        "district": "Chennai",
        "city": "Chennai",
        "established_year": 1959,
        "college_type": "Government",
        "website": "https://www.iitm.ac.in",
        "affiliation": "Deemed University",
        "university_name": "Indian Institute of Technology Madras",
        "placement_rate": 98.5,
        "average_package": 25.0,
        "student_count": 8000,
        "faculty_count": 550,
    },
    {
        "name": "Indian Institute of Technology Kanpur",
        "acronym": "IIT-K",
        "state_id": "s27",
        "district": "Kanpur",
        "city": "Kanpur",
        "established_year": 1959,
        "college_type": "Government",
        "website": "https://www.iitk.ac.in",
        "affiliation": "Deemed University",
        "university_name": "Indian Institute of Technology Kanpur",
        "placement_rate": 97.5,
        "average_package": 23.0,
        "student_count": 5500,
        "faculty_count": 400,
    },
    {
        "name": "Indian Institute of Technology Kharagpur",
        "acronym": "IIT-KGP",
        "state_id": "s28",
        "district": "Paschim Medinipur",
        "city": "Kharagpur",
        "established_year": 1951,
        "college_type": "Government",
        "website": "https://www.iitkgp.ac.in",
        "affiliation": "Deemed University",
        "university_name": "Indian Institute of Technology Kharagpur",
        "placement_rate": 96.0,
        "average_package": 22.0,
        "student_count": 7500,
        "faculty_count": 450,
    },
    {
        "name": "Indian Institute of Technology Roorkee",
        "acronym": "IIT-R",
        "state_id": "s30",
        "district": "Haridwar",
        "city": "Roorkee",
        "established_year": 1847,
        "college_type": "Government",
        "website": "https://www.iitr.ac.in",
        "affiliation": "Deemed University",
        "university_name": "Indian Institute of Technology Roorkee",
        "placement_rate": 95.0,
        "average_package": 20.0,
        "student_count": 6000,
        "faculty_count": 380,
    },
    {
        "name": "National Institute of Technology Tiruchirappalli",
        "acronym": "NIT-T",
        "state_id": "s23",
        "district": "Tiruchirappalli",
        "city": "Tiruchirappalli",
        "established_year": 1964,
        "college_type": "Government",
        "website": "https://www.nitt.edu",
        "affiliation": "Deemed University",
        "university_name": "National Institute of Technology Tiruchirappalli",
        "placement_rate": 94.0,
        "average_package": 18.0,
        "student_count": 5000,
        "faculty_count": 350,
    },
    {
        "name": "Birla Institute of Technology and Science Pilani",
        "acronym": "BITS",
        "state_id": "s8",
        "district": "Pilani",
        "city": "Pilani",
        "established_year": 1964,
        "college_type": "Deemed",
        "website": "https://www.bits-pilani.ac.in",
        "affiliation": "Deemed University",
        "university_name": "Birla Institute of Technology and Science",
        "placement_rate": 97.0,
        "average_package": 21.0,
        "student_count": 4500,
        "faculty_count": 300,
    },
    {
        "name": "Vellore Institute of Technology",
        "acronym": "VIT",
        "state_id": "s23",
        "district": "Vellore",
        "city": "Vellore",
        "established_year": 1984,
        "college_type": "Private",
        "website": "https://www.vit.ac.in",
        "affiliation": "Deemed University",
        "university_name": "Vellore Institute of Technology",
        "placement_rate": 92.0,
        "average_package": 12.0,
        "student_count": 10000,
        "faculty_count": 600,
    },
    {
        "name": "International Institute of Information Technology Hyderabad",
        "acronym": "IIIT-H",
        "state_id": "s25",
        "district": "Rangareddy",
        "city": "Hyderabad",
        "established_year": 1998,
        "college_type": "Deemed",
        "website": "https://www.iiit.ac.in",
        "affiliation": "Deemed University",
        "university_name": "International Institute of Information Technology Hyderabad",
        "placement_rate": 96.5,
        "average_package": 20.0,
        "student_count": 3000,
        "faculty_count": 200,
    },
]

RANKINGS = [
    {
        "institution_name": "Indian Institute of Technology Bombay",
        "year": 2024,
        "nirf_ranking": 3,
        "qs_world_ranking": 149,
        "toi_ranking": 2,
    },
    {
        "institution_name": "Indian Institute of Technology Bombay",
        "year": 2025,
        "nirf_ranking": 3,
        "qs_world_ranking": 177,
        "toi_ranking": 2,
    },
    {
        "institution_name": "Indian Institute of Technology Delhi",
        "year": 2024,
        "nirf_ranking": 2,
        "qs_world_ranking": 197,
        "toi_ranking": 3,
    },
    {
        "institution_name": "Indian Institute of Technology Delhi",
        "year": 2025,
        "nirf_ranking": 2,
        "qs_world_ranking": 197,
        "toi_ranking": 3,
    },
    {
        "institution_name": "Indian Institute of Technology Madras",
        "year": 2024,
        "nirf_ranking": 1,
        "qs_world_ranking": 227,
        "toi_ranking": 1,
    },
    {
        "institution_name": "Indian Institute of Technology Madras",
        "year": 2025,
        "nirf_ranking": 1,
        "qs_world_ranking": 227,
        "toi_ranking": 1,
    },
    {
        "institution_name": "Indian Institute of Technology Kanpur",
        "year": 2024,
        "nirf_ranking": 5,
        "qs_world_ranking": 263,
        "toi_ranking": 5,
    },
    {
        "institution_name": "Indian Institute of Technology Kanpur",
        "year": 2025,
        "nirf_ranking": 4,
        "qs_world_ranking": 263,
        "toi_ranking": 5,
    },
    {
        "institution_name": "Indian Institute of Technology Kharagpur",
        "year": 2024,
        "nirf_ranking": 6,
        "qs_world_ranking": 269,
        "toi_ranking": 6,
    },
    {
        "institution_name": "Indian Institute of Technology Kharagpur",
        "year": 2025,
        "nirf_ranking": 5,
        "qs_world_ranking": 269,
        "toi_ranking": 6,
    },
    {
        "institution_name": "Indian Institute of Technology Roorkee",
        "year": 2024,
        "nirf_ranking": 8,
        "qs_world_ranking": 381,
        "toi_ranking": 7,
    },
    {
        "institution_name": "Indian Institute of Technology Roorkee",
        "year": 2025,
        "nirf_ranking": 7,
        "qs_world_ranking": 381,
        "toi_ranking": 7,
    },
    {
        "institution_name": "National Institute of Technology Tiruchirappalli",
        "year": 2024,
        "nirf_ranking": 9,
        "qs_world_ranking": 701,
        "toi_ranking": 8,
    },
    {
        "institution_name": "National Institute of Technology Tiruchirappalli",
        "year": 2025,
        "nirf_ranking": 9,
        "qs_world_ranking": 701,
        "toi_ranking": 8,
    },
    {
        "institution_name": "Birla Institute of Technology and Science Pilani",
        "year": 2024,
        "nirf_ranking": 22,
        "qs_world_ranking": 651,
        "toi_ranking": 15,
    },
    {
        "institution_name": "Birla Institute of Technology and Science Pilani",
        "year": 2025,
        "nirf_ranking": 20,
        "qs_world_ranking": 651,
        "toi_ranking": 15,
    },
    {
        "institution_name": "Vellore Institute of Technology",
        "year": 2024,
        "nirf_ranking": 12,
        "qs_world_ranking": 851,
        "toi_ranking": 10,
    },
    {
        "institution_name": "Vellore Institute of Technology",
        "year": 2025,
        "nirf_ranking": 11,
        "qs_world_ranking": 851,
        "toi_ranking": 10,
    },
    {
        "institution_name": "International Institute of Information Technology Hyderabad",
        "year": 2024,
        "nirf_ranking": 45,
        "qs_world_ranking": None,
        "toi_ranking": None,
    },
    {
        "institution_name": "International Institute of Information Technology Hyderabad",
        "year": 2025,
        "nirf_ranking": 42,
        "qs_world_ranking": None,
        "toi_ranking": None,
    },
]

USERS = [
    {
        "email": "rahul@example.com",
        "full_name": "Rahul Sharma",
        "college_name": "Indian Institute of Technology Bombay",
        "graduation_year": 2023,
        "degree_type": "B.Tech",
    },
    {
        "email": "priya@example.com",
        "full_name": "Priya Patel",
        "college_name": "Indian Institute of Technology Delhi",
        "graduation_year": 2022,
        "degree_type": "M.Tech",
    },
    {
        "email": "arjun@example.com",
        "full_name": "Arjun Kumar",
        "college_name": "National Institute of Technology Tiruchirappalli",
        "graduation_year": 2024,
        "degree_type": "B.Tech",
    },
    {
        "email": "sneha@example.com",
        "full_name": "Sneha Reddy",
        "college_name": "Vellore Institute of Technology",
        "graduation_year": 2023,
        "degree_type": "B.Tech",
    },
    {
        "email": "amit@example.com",
        "full_name": "Amit Singh",
        "college_name": "Birla Institute of Technology and Science Pilani",
        "graduation_year": 2021,
        "degree_type": "B.E",
    },
]

SEED_PASSWORD = "Password123!"

REVIEWS = [
    # ---- IIT Bombay ----
    {
        "institution_name": "Indian Institute of Technology Bombay",
        "user_email": "rahul@example.com",
        "title": "World-class academics and unmatched placements",
        "content": "IIT Bombay lived up to every expectation. The curriculum is rigorous, the faculty are approachable, and the peer group pushes you to be better. Placements are stellar - most CSE students get offers above 30 LPA.",
        "rating": 4.8,
        "academics_rating": 5.0,
        "infrastructure_rating": 4.5,
        "placement_rating": 5.0,
        "campus_life_rating": 4.5,
        "fees_rating": 4.0,
        "batch_year": 2023,
    },
    {
        "institution_name": "Indian Institute of Technology Bombay",
        "user_email": None,
        "is_anonymous": True,
        "title": "Great college but overcrowded",
        "content": "Academically excellent no doubt, but hostels are old and the campus gets very crowded during peak hours. Mess food is average. Still, the brand value and education quality make up for it.",
        "rating": 4.0,
        "academics_rating": 4.5,
        "infrastructure_rating": 3.0,
        "placement_rating": 5.0,
        "campus_life_rating": 3.5,
        "fees_rating": 4.0,
        "batch_year": 2024,
    },
    {
        "institution_name": "Indian Institute of Technology Bombay",
        "user_email": None,
        "is_anonymous": True,
        "title": "Research opportunities are abundant",
        "content": "If you are interested in research, IIT Bombay is the place to be. Multiple labs, funded projects, and international collaborations. I published two papers during my B.Tech.",
        "rating": 4.7,
        "academics_rating": 5.0,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.5,
        "campus_life_rating": 4.5,
        "fees_rating": 4.0,
        "batch_year": 2022,
    },
    # ---- IIT Delhi ----
    {
        "institution_name": "Indian Institute of Technology Delhi",
        "user_email": "priya@example.com",
        "title": "Strong academics, competitive environment",
        "content": "IIT Delhi has a very competitive atmosphere which can be both motivating and stressful. The faculty in the EE department are outstanding. Campus is well-connected to the city.",
        "rating": 4.5,
        "academics_rating": 5.0,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.5,
        "campus_life_rating": 4.0,
        "fees_rating": 4.0,
        "batch_year": 2022,
    },
    {
        "institution_name": "Indian Institute of Technology Delhi",
        "user_email": None,
        "is_anonymous": True,
        "title": "Good but hostels need renovation",
        "content": "The academics and placements are top-notch, but the hostel infrastructure is aging. Wi-Fi connectivity is inconsistent. The sports facilities are decent though.",
        "rating": 4.0,
        "academics_rating": 4.5,
        "infrastructure_rating": 3.0,
        "placement_rating": 4.5,
        "campus_life_rating": 3.5,
        "fees_rating": 4.0,
        "batch_year": 2023,
    },
    # ---- IIT Madras ----
    {
        "institution_name": "Indian Institute of Technology Madras",
        "user_email": None,
        "is_anonymous": True,
        "title": "Best IIT campus in India",
        "content": "IIT Madras has the most beautiful campus - lush green, well-maintained, and peaceful. The academics are demanding but the support system is strong. Research culture is excellent.",
        "rating": 4.8,
        "academics_rating": 5.0,
        "infrastructure_rating": 5.0,
        "placement_rating": 4.5,
        "campus_life_rating": 5.0,
        "fees_rating": 4.0,
        "batch_year": 2024,
    },
    {
        "institution_name": "Indian Institute of Technology Madras",
        "user_email": None,
        "is_anonymous": True,
        "title": "Tough academics but worth it",
        "content": "The workload is heavy, especially in the first two years. But the depth of learning is unmatched. Placements for CSE and EE are fantastic.",
        "rating": 4.5,
        "academics_rating": 5.0,
        "infrastructure_rating": 4.5,
        "placement_rating": 4.5,
        "campus_life_rating": 4.0,
        "fees_rating": 4.0,
        "batch_year": 2023,
    },
    # ---- IIT Kanpur ----
    {
        "institution_name": "Indian Institute of Technology Kanpur",
        "user_email": None,
        "is_anonymous": True,
        "title": "Excellent CSE department",
        "content": "IIT Kanpur's CSE department is one of the best in the country. The curriculum is well-structured and the coding culture is strong. Campus is a bit isolated but has everything you need.",
        "rating": 4.3,
        "academics_rating": 5.0,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.5,
        "campus_life_rating": 3.5,
        "fees_rating": 4.0,
        "batch_year": 2024,
    },
    {
        "institution_name": "Indian Institute of Technology Kanpur",
        "user_email": None,
        "is_anonymous": True,
        "title": "Good academics, limited social life",
        "content": "Academically solid, especially for CSE and Mathematics. But the campus is far from the city and social life can be limited. The open air theatre and gymkhana events compensate.",
        "rating": 4.0,
        "academics_rating": 4.5,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.5,
        "campus_life_rating": 3.0,
        "fees_rating": 4.0,
        "batch_year": 2023,
    },
    # ---- IIT Kharagpur ----
    {
        "institution_name": "Indian Institute of Technology Kharagpur",
        "user_email": None,
        "is_anonymous": True,
        "title": "Largest IIT, great variety",
        "content": "KGP has the widest range of courses and clubs. The campus is massive - you will need a cycle. Academics are good across all departments. The alumni network is incredibly strong.",
        "rating": 4.2,
        "academics_rating": 4.5,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.0,
        "campus_life_rating": 4.5,
        "fees_rating": 4.0,
        "batch_year": 2022,
    },
    # ---- IIT Roorkee ----
    {
        "institution_name": "Indian Institute of Technology Roorkee",
        "user_email": None,
        "is_anonymous": True,
        "title": "Historic campus with modern academics",
        "content": "One of the oldest engineering institutions in Asia. The main building is iconic. Academic quality is strong, especially in Civil and Mechanical. Placements have improved significantly in recent years.",
        "rating": 4.0,
        "academics_rating": 4.0,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.0,
        "campus_life_rating": 4.0,
        "fees_rating": 4.0,
        "batch_year": 2024,
    },
    {
        "institution_name": "Indian Institute of Technology Roorkee",
        "user_email": None,
        "is_anonymous": True,
        "title": "Decent college, improving placements",
        "content": "The college is good academically but the placement scene was average when I graduated. It has improved a lot now. Campus life is enjoyable with the Himalayan backdrop.",
        "rating": 3.8,
        "academics_rating": 4.0,
        "infrastructure_rating": 3.5,
        "placement_rating": 3.5,
        "campus_life_rating": 4.5,
        "fees_rating": 4.0,
        "batch_year": 2022,
    },
    # ---- NIT Trichy ----
    {
        "institution_name": "National Institute of Technology Tiruchirappalli",
        "user_email": "arjun@example.com",
        "title": "Best NIT in the country",
        "content": "NIT Trichy offers an IIT-level education at a fraction of the cost. The ECE and CSE departments are excellent. Placements are strong, with many top companies visiting campus.",
        "rating": 4.3,
        "academics_rating": 4.5,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.5,
        "campus_life_rating": 4.0,
        "fees_rating": 4.5,
        "batch_year": 2024,
    },
    {
        "institution_name": "National Institute of Technology Tiruchirappalli",
        "user_email": None,
        "is_anonymous": True,
        "title": "Good value for money",
        "content": "Compared to private colleges, NIT Trichy gives you an excellent education at a very affordable fee. The campus is clean and well-maintained. South Indian food in the mess is a bonus.",
        "rating": 4.2,
        "academics_rating": 4.0,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.0,
        "campus_life_rating": 4.0,
        "fees_rating": 5.0,
        "batch_year": 2023,
    },
    # ---- BITS Pilani ----
    {
        "institution_name": "Birla Institute of Technology and Science Pilani",
        "user_email": "amit@example.com",
        "title": "Excellent practice-oriented education",
        "content": "BITS Pilani focuses heavily on practical learning. The PS (Practice School) program is unique and gives you real industry experience. Placements are great, especially for CSE.",
        "rating": 4.5,
        "academics_rating": 4.5,
        "infrastructure_rating": 4.5,
        "placement_rating": 4.5,
        "campus_life_rating": 4.5,
        "fees_rating": 3.5,
        "batch_year": 2021,
    },
    {
        "institution_name": "Birla Institute of Technology and Science Pilani",
        "user_email": None,
        "is_anonymous": True,
        "title": "Great college but expensive",
        "content": "The education quality is excellent and placements are strong, but the fee structure is steep compared to government colleges. The campus is well-equipped and the culture is vibrant.",
        "rating": 4.0,
        "academics_rating": 4.5,
        "infrastructure_rating": 4.5,
        "placement_rating": 4.5,
        "campus_life_rating": 4.0,
        "fees_rating": 3.0,
        "batch_year": 2023,
    },
    {
        "institution_name": "Birla Institute of Technology and Science Pilani",
        "user_email": None,
        "is_anonymous": True,
        "title": "Strong coding culture",
        "content": "BITS has an amazing coding culture. Club activities, hackathons, and competitive programming are taken seriously. The curriculum is industry-relevant.",
        "rating": 4.4,
        "academics_rating": 4.5,
        "infrastructure_rating": 4.0,
        "placement_rating": 4.5,
        "campus_life_rating": 4.5,
        "fees_rating": 3.5,
        "batch_year": 2022,
    },
    # ---- VIT ----
    {
        "institution_name": "Vellore Institute of Technology",
        "user_email": "sneha@example.com",
        "title": "Good campus, average academics",
        "content": "VIT has a beautiful campus and decent infrastructure. However, the academics feel outdated in some departments. Placements are okay for CSE but average for other branches.",
        "rating": 3.5,
        "academics_rating": 3.0,
        "infrastructure_rating": 4.5,
        "placement_rating": 3.5,
        "campus_life_rating": 4.0,
        "fees_rating": 3.0,
        "batch_year": 2023,
    },
    {
        "institution_name": "Vellore Institute of Technology",
        "user_email": None,
        "is_anonymous": True,
        "title": "Strict rules but good facilities",
        "content": "VIT is known for its strict rules - in-time, dress code, attendance. But the facilities like labs, library, and sports complexes are well-funded. Good for students who need discipline.",
        "rating": 3.5,
        "academics_rating": 3.5,
        "infrastructure_rating": 4.5,
        "placement_rating": 3.5,
        "campus_life_rating": 3.0,
        "fees_rating": 3.0,
        "batch_year": 2024,
    },
    {
        "institution_name": "Vellore Institute of Technology",
        "user_email": None,
        "is_anonymous": True,
        "title": "Overcrowded but improving",
        "content": "Too many students for the available resources. Class sizes are huge. But the administration is investing in new buildings and labs. Placements are improving year by year.",
        "rating": 3.2,
        "academics_rating": 3.0,
        "infrastructure_rating": 3.5,
        "placement_rating": 3.0,
        "campus_life_rating": 3.5,
        "fees_rating": 3.0,
        "batch_year": 2023,
    },
    # ---- IIIT Hyderabad ----
    {
        "institution_name": "International Institute of Information Technology Hyderabad",
        "user_email": None,
        "is_anonymous": True,
        "title": "Best college for CS/IT in India",
        "content": "IIIT Hyderabad is a powerhouse for computer science. The research culture, coding environment, and faculty quality are at par with the best IITs. Small batch size means more attention.",
        "rating": 4.6,
        "academics_rating": 5.0,
        "infrastructure_rating": 4.0,
        "placement_rating": 5.0,
        "campus_life_rating": 4.0,
        "fees_rating": 4.0,
        "batch_year": 2024,
    },
    {
        "institution_name": "International Institute of Information Technology Hyderabad",
        "user_email": None,
        "is_anonymous": True,
        "title": "Niche but excellent",
        "content": "IIIT-H is very focused on IT and CS. If that is your interest, there is no better place. The dual-degree program is rigorous. Campus is compact but functional.",
        "rating": 4.3,
        "academics_rating": 5.0,
        "infrastructure_rating": 3.5,
        "placement_rating": 4.5,
        "campus_life_rating": 3.5,
        "fees_rating": 4.0,
        "batch_year": 2023,
    },
]


# ---------------------------------------------------------------------------
# Seed functions
# ---------------------------------------------------------------------------


async def _seed_institutions(cur) -> dict[str, str]:
    """Insert institutions and return {name: id} mapping."""
    name_to_id: dict[str, str] = {}
    for inst in INSTITUTIONS:
        inst_id = str(_uuid.uuid4())
        query = """
            INSERT INTO institutions
            (id, name, acronym, state_id, district, city, established_year,
             college_type, website, affiliation, university_name, placement_rate,
             average_package, student_count, faculty_count, ranking_score,
             rank_position)
            SELECT %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            WHERE NOT EXISTS (SELECT 1 FROM institutions WHERE name = %s)
        """
        await cur.execute(
            query,
            (
                inst_id,
                inst["name"],
                inst["acronym"],
                inst["state_id"],
                inst["district"],
                inst["city"],
                inst["established_year"],
                inst["college_type"],
                inst["website"],
                inst["affiliation"],
                inst["university_name"],
                inst["placement_rate"],
                inst["average_package"],
                inst["student_count"],
                inst["faculty_count"],
                100.0,
                len(INSTITUTIONS) + 1,
                inst["name"],
            ),
        )
        logger.info("seeded_institution", name=inst["name"])
        name_to_id[str(inst["name"])] = inst_id
    return name_to_id


async def _seed_rankings(cur, name_to_id: dict[str, str]) -> None:
    """Insert institution rankings."""
    for ranking in RANKINGS:
        inst_id = name_to_id.get(str(ranking["institution_name"]))
        if not inst_id:
            continue
        ranking_id = str(_uuid.uuid4())
        query = """
            INSERT INTO institution_rankings
            (id, institution_id, year, nirf_ranking, qs_world_ranking, toi_ranking)
            SELECT %s, %s, %s, %s, %s, %s
            WHERE NOT EXISTS (
                SELECT 1 FROM institution_rankings
                WHERE institution_id = %s AND year = %s
            )
        """
        await cur.execute(
            query,
            (
                ranking_id,
                inst_id,
                ranking["year"],
                ranking["nirf_ranking"],
                ranking["qs_world_ranking"],
                ranking["toi_ranking"],
                inst_id,
                ranking["year"],
            ),
        )
        logger.info("seeded_ranking", institution=ranking["institution_name"], year=ranking["year"])


async def _seed_users(cur, name_to_id: dict[str, str]) -> dict[str, str]:
    """Insert seed users and return {email: id} mapping."""
    email_to_id: dict[str, str] = {}
    pw_hash = hash_password(SEED_PASSWORD)
    for user in USERS:
        user_id = str(_uuid.uuid4())
        college_id = name_to_id.get(str(user.get("college_name", "")))
        query = """
            INSERT INTO users
            (id, email, password_hash, full_name, college_id, graduation_year,
             degree_type, is_active, email_verified)
            SELECT %s, %s, %s, %s, %s, %s, %s, TRUE, TRUE
            WHERE NOT EXISTS (SELECT 1 FROM users WHERE email = %s)
        """
        await cur.execute(
            query,
            (
                user_id,
                user["email"],
                pw_hash,
                user["full_name"],
                college_id,
                user["graduation_year"],
                user["degree_type"],
                user["email"],
            ),
        )
        logger.info("seeded_user", email=user["email"])
        email_to_id[str(user["email"])] = user_id
    return email_to_id


async def _seed_reviews(cur, name_to_id: dict[str, str], email_to_id: dict[str, str]) -> None:
    """Insert reviews."""
    for review in REVIEWS:
        review_id = str(_uuid.uuid4())
        inst_id = name_to_id.get(str(review["institution_name"]))
        if not inst_id:
            continue

        user_id = None
        is_anonymous = review.get("is_anonymous", False)
        is_verified = False
        if review.get("user_email") and review["user_email"] in email_to_id:
            user_id = email_to_id[review["user_email"]]
            is_anonymous = False
            is_verified = True

        query = """
            INSERT INTO reviews
            (id, college_id, user_id, is_anonymous, is_verified,
             title, content, rating,
             academics_rating, infrastructure_rating, placement_rating,
             campus_life_rating, fees_rating,
             batch_year, status)
            SELECT %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'approved'
            WHERE NOT EXISTS (SELECT 1 FROM reviews WHERE title = %s AND college_id = %s)
        """
        await cur.execute(
            query,
            (
                review_id,
                inst_id,
                user_id,
                is_anonymous,
                is_verified,
                review["title"],
                review["content"],
                review["rating"],
                review.get("academics_rating"),
                review.get("infrastructure_rating"),
                review.get("placement_rating"),
                review.get("campus_life_rating"),
                review.get("fees_rating"),
                review.get("batch_year"),
                review["title"],
                inst_id,
            ),
        )
        logger.info("seeded_review", title=review["title"])


async def _update_denormalized_counts(cur) -> None:
    """Recalculate review_count, avg_rating, verified_review_count on institutions."""
    query = """
        UPDATE institutions i SET
            review_count = (
                SELECT COUNT(*) FROM reviews r
                WHERE r.college_id = i.id AND r.is_deleted = FALSE
            ),
            verified_review_count = (
                SELECT COUNT(*) FROM reviews r
                WHERE r.college_id = i.id AND r.is_verified = TRUE AND r.is_deleted = FALSE
            ),
            avg_rating = (
                SELECT COALESCE(AVG(r.rating), 0) FROM reviews r
                WHERE r.college_id = i.id AND r.is_deleted = FALSE
            )
    """
    await cur.execute(query)
    logger.info("updated_denormalized_counts")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


async def seed_database():
    """Seed the database with institutions, rankings, users, and reviews."""
    from app.config import settings

    setup_logging(log_level="INFO", environment="development")

    pool_config = PoolConfig(
        host=settings.get_db_host(),
        port=settings.get_db_port(),
        db=settings.get_db_name(),
        user=settings.get_db_user(),
        password=settings.get_db_password(),
        pool_size=1,
    )

    try:
        await create_pool(pool_config)
        pool = get_pool()

        logger.info("seeding_database")

        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                name_to_id = await _seed_institutions(cur)
                await _seed_rankings(cur, name_to_id)
                email_to_id = await _seed_users(cur, name_to_id)
                await _seed_reviews(cur, name_to_id, email_to_id)
                await _update_denormalized_counts(cur)

        logger.info("database_seeding_completed")

    except Exception as e:
        logger.error("seeding_failed", error=str(e))
        raise
    finally:
        await close_pool()


if __name__ == "__main__":
    asyncio.run(seed_database())
