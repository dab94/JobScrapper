"""
Rule-Based Job Matching System
================================
A transparent, AI-free job matching scorer that uses keyword matching,
weighted scoring, and predefined logic to evaluate job fit.

No AI/LLM dependencies - fully deterministic and explainable.

Usage:
    from job_matcher import JobMatchScorer
    
    scorer = JobMatchScorer(candidate_profile)
    result = scorer.score_job(job_data)
    
Author: Diego Beltran
License: MIT
"""

import re
import pandas as pd
from typing import Dict, List, Tuple, Any


class JobMatchScorer:
    """
    Rule-based job matching system without AI/LLM dependencies.
    Uses keyword matching, weighted scoring, and predefined logic.
    """
    
    def __init__(self, candidate_profile: Dict[str, Any] = None):
        """
        Initialize the scorer with a candidate profile.
        
        Args:
            candidate_profile: Dict containing candidate's skills, experience, and context
                If None, uses a default profile (Diego's profile as example)
        """
        self.candidate_profile = candidate_profile or self._get_default_profile()
        
        # Job title relevance weights (higher = better match)
        self.title_patterns = {
            'data engineer': {'weight': 5, 'keywords': ['data engineer']},
            'analytics engineer': {'weight': 3, 'keywords': ['analytics engineer', 'analytical engineer']},
            'data platform': {'weight': 4, 'keywords': ['data platform', 'platform engineer']},
            'ml engineer': {'weight': 3, 'keywords': ['ml engineer', 'machine learning engineer', 'mlops']},
            'data scientist': {'weight': 4, 'keywords': ['data scientist']},
            'data analyst': {'weight': 3, 'keywords': ['data analyst', 'business intelligence']},
            'software engineer - data': {'weight': 2, 'keywords': ['software engineer.*data', 'backend.*data']},
            'devops': {'weight': 2, 'keywords': ['devops', 'site reliability']},
            'software engineer': {'weight': 1, 'keywords': ['software engineer', 'software developer']},
        }
        
        # Market entry barriers (penalties for newcomers)
        self.barrier_patterns = {
            'canadian_experience': {
                'pattern': r'\bcanadian (work )?experience\b',
                'penalty': 2.0
            },
            'onsite_only': {
                'pattern': r'\b(on-?site|in-?office|office[\s-]based)\b',
                'exclude_pattern': r'\b(hybrid|remote|flexible)\b',
                'penalty': 1.0
            },
            'security_clearance': {
                'pattern': r'\b(security clearance|clearance required)\b',
                'penalty': 3.0
            },
            'local_only': {
                'pattern': r'\b(local candidates only|must be located|vancouver area only)\b',
                'penalty': 1.5
            }
        }
        
        # Company size adjustments
        self.company_size_adjustments = {
            'large': {'keywords': ['10000+', '5000-10000', '1000-5000'], 'adjustment': 0.5},
            'small': {'keywords': ['1-50', '51-200'], 'adjustment': -0.5}
        }
        
        # Entry advantages (bonuses for easier market entry)
        self.entry_advantages = {
            'remote': {'pattern': r'\b(remote|work from home|distributed team)\b', 'bonus': 1.0},
            'contract': {'pattern': r'\b(contract|contractor|consulting|consultant|freelance)\b', 'bonus': 1.0},
            'hybrid': {'pattern': r'\bhybrid\b', 'bonus': 0.5}
        }

    def _get_default_profile(self) -> Dict[str, Any]:
        """Return default candidate profile (Diego's profile as example)"""
        return {
            'core_skills': {
                'python': 5, 'sql': 5, 'pyspark': 4, 'databricks': 5,
                'azure': 5, 'aws': 4, 'gcp': 4, 'spark': 4,
                'etl': 5, 'pipeline': 5, 'terraform': 4, 'cicd': 4,
                'ci/cd': 4, 'power bi': 4, 'powerbi': 4, 'kafka': 3,
                'docker': 3, 'azure data factory': 5, 'adf': 5,
                'synapse': 4, 'microsoft fabric': 5, 'azure ml': 4,
                'machine learning': 3, 'dax': 4, 'bigquery': 4
            },
            'secondary_skills': {
                'azure devops': 3, 'github actions': 3, 'cloudformation': 3,
                'postgresql': 3, 'sql server': 3, 'mongodb': 2,
                'azure openai': 3, 'event hubs': 2, 'stream analytics': 2
            },
            'missing_skills': {
                'kubernetes': 0, 'k8s': 0, 'airflow': 0, 'dbt': 0,
                'snowflake': 0, 'redshift': 0, 'scala': 1, 'java': 0,
                'golang': 0, 'tableau': 0
            },
            'experience_years': 5,
            'is_senior': True,
            'has_canadian_experience': False,
            'is_newcomer': True,
            'consulting_background': True,
            'mba_in_progress': True,
            'location': 'vancouver'
        }

    def extract_skills(self, text: str) -> Tuple[List[str], List[str]]:
        """
        Extract matching and missing skills from job description.
        
        Args:
            text: Job description text
            
        Returns:
            Tuple of (matching_skills, missing_skills)
        """
        text_lower = text.lower()
        matching = []
        missing = []
        
        # Check core skills
        for skill, proficiency in self.candidate_profile['core_skills'].items():
            pattern = r'\b' + re.escape(skill.replace('/', r'\/')) + r'\b'
            if re.search(pattern, text_lower):
                matching.append(skill.title())
        
        # Check secondary skills
        for skill in self.candidate_profile['secondary_skills'].keys():
            pattern = r'\b' + re.escape(skill.replace('/', r'\/')) + r'\b'
            if re.search(pattern, text_lower):
                matching.append(skill.title())
        
        # Check missing skills
        for skill in self.candidate_profile['missing_skills'].keys():
            pattern = r'\b' + re.escape(skill.replace('/', r'\/')) + r'\b'
            if re.search(pattern, text_lower):
                missing.append(skill.title())
        
        # Remove duplicates and limit
        matching = list(set(matching))[:8]
        missing = list(set(missing))[:6]
        
        return matching, missing

    def calculate_title_score(self, title: str) -> Tuple[float, str]:
        """
        Calculate score based on job title relevance.
        
        Args:
            title: Job title
            
        Returns:
            Tuple of (score, category)
        """
        title_lower = title.lower()
        best_match = None
        best_weight = 0
        
        for category, info in self.title_patterns.items():
            for keyword in info['keywords']:
                if re.search(keyword, title_lower):
                    if info['weight'] > best_weight:
                        best_weight = info['weight']
                        best_match = category
                        break
        
        return best_weight, best_match or 'other'

    def calculate_skill_score(self, matching_skills: List[str], description: str) -> float:
        """
        Calculate score based on skill matches weighted by proficiency.
        
        Args:
            matching_skills: List of matching skills
            description: Job description
            
        Returns:
            Skill score (0-5)
        """
        score = 0.0
        
        for skill in matching_skills:
            skill_lower = skill.lower()
            if skill_lower in self.candidate_profile['core_skills']:
                score += 0.4 * self.candidate_profile['core_skills'][skill_lower]
            elif skill_lower in self.candidate_profile['secondary_skills']:
                score += 0.2 * self.candidate_profile['secondary_skills'][skill_lower]
        
        return min(score, 5.0)  # Cap at 5 points

    def calculate_barrier_penalties(self, description: str, company_size: str) -> float:
        """
        Calculate penalties for market entry barriers (for newcomers).
        
        Args:
            description: Job description
            company_size: Company size category
            
        Returns:
            Total penalty score
        """
        desc_lower = description.lower()
        penalty = 0.0
        
        # Check explicit barriers
        for barrier_name, barrier_info in self.barrier_patterns.items():
            if re.search(barrier_info['pattern'], desc_lower):
                # Check for exclusion pattern
                if 'exclude_pattern' in barrier_info:
                    if not re.search(barrier_info['exclude_pattern'], desc_lower):
                        penalty += barrier_info['penalty']
                else:
                    penalty += barrier_info['penalty']
        
        # Company size adjustment
        company_lower = company_size.lower() if pd.notna(company_size) else ''
        for size_type, size_info in self.company_size_adjustments.items():
            if any(keyword in company_lower for keyword in size_info['keywords']):
                penalty -= size_info['adjustment']  # negative means bonus
        
        return penalty

    def calculate_entry_advantages(self, description: str, is_remote: str) -> float:
        """
        Calculate bonuses for easier market entry (remote, contract, etc).
        
        Args:
            description: Job description
            is_remote: Remote flag from job posting
            
        Returns:
            Total bonus score
        """
        desc_lower = description.lower()
        bonus = 0.0
        
        for advantage_name, advantage_info in self.entry_advantages.items():
            if re.search(advantage_info['pattern'], desc_lower):
                bonus += advantage_info['bonus']
        
        # Remote flag bonus
        if str(is_remote).lower() == 'true':
            bonus += 0.5
        
        return bonus

    def calculate_seniority_adjustment(self, title: str, description: str) -> float:
        """
        Adjust score based on seniority match.
        
        Args:
            title: Job title
            description: Job description
            
        Returns:
            Adjustment score
        """
        title_lower = title.lower()
        desc_lower = description.lower()
        adjustment = 0.0
        
        # Check if senior role
        is_senior_role = 'senior' in title_lower or 'sr.' in title_lower
        has_experience_req = re.search(r'(\d+)\+?\s*years?', desc_lower)
        
        if is_senior_role and has_experience_req:
            years_match = re.search(r'(\d+)\+?\s*years?', desc_lower)
            if years_match:
                required_years = int(years_match.group(1))
                if required_years <= self.candidate_profile['experience_years']:
                    adjustment += 0.5  # Good match
        
        # Penalty for entry-level
        if any(word in title_lower for word in ['junior', 'entry', 'training', 'intern']):
            adjustment -= 2.0
        
        # Extra penalty for senior roles as newcomer
        if is_senior_role and self.candidate_profile.get('is_newcomer', False):
            adjustment -= 0.5
        
        return adjustment

    def generate_rationale(self, score: int, title_category: str, 
                          matching_count: int, penalties: float, 
                          bonuses: float, company: str) -> str:
        """Generate human-readable match rationale"""
        
        barrier_text = ""
        if penalties > 2:
            barrier_text = " However, significant market entry barriers exist (Canadian experience required or security clearance). "
        elif penalties > 1:
            barrier_text = " As a newcomer without local work experience, this role has notable hiring barriers. "
        elif penalties > 0.5:
            barrier_text = " Being new to the market is a consideration, though strong technical skills should help. "
        
        if score >= 8:
            return f"Excellent technical match with strong skill alignment ({matching_count} matching skills). Role category '{title_category}' directly matches expertise.{barrier_text}Remote/consulting nature or large company structure provides good entry opportunity. HIGH PRIORITY."
        
        elif score >= 6:
            return f"Strong fit with {matching_count} matching skills in '{title_category}' category. Technical requirements align well with experience level.{barrier_text}Emphasize global projects and remote delivery success. Include local credentials if available. RECOMMENDED."
        
        elif score >= 4:
            if penalties > 1.5:
                return f"Moderate technical match but significant newcomer barriers present.{barrier_text}May face strong competition from local candidates. Apply strategically. COMPETITIVE."
            else:
                return f"Moderate alignment with some skill overlap in '{title_category}' area.{barrier_text}Role requirements partially match expertise. Worth applying but not top priority. CONSIDER."
        
        elif score >= 2:
            return f"Limited match. Role category '{title_category}' diverges from core focus.{barrier_text}Weak skill alignment and market entry challenges. LOW PRIORITY."
        
        else:
            return f"Poor match. Either significantly mismatched in level/domain, or severe barriers.{barrier_text}Not recommended. SKIP."

    def generate_cv_tip(self, title: str, description: str, 
                        title_category: str, matching_skills: List[str],
                        penalties: float) -> str:
        """Generate CV tailoring advice"""
        
        desc_lower = description.lower()
        
        # Base tips by category
        base_tips = {
            'data engineer': "Lead with ETL/ELT pipeline experience across cloud platforms. Emphasize scalability, performance improvements, and automation.",
            'analytics engineer': "Feature data platform architecture, modern data stack tools, and business intelligence delivery.",
            'data platform': "Emphasize platform architecture, pipeline optimization, multi-cloud deployment, and scalability achievements.",
            'ml engineer': "Highlight ML/AI systems, model deployment, MLOps practices, and business impact of AI solutions.",
            'data analyst': "Lead with BI tools expertise, data visualization, business impact of analytics, and stakeholder communication.",
            'devops': "Emphasize infrastructure as code, CI/CD automation, cloud optimization, and multi-environment deployment.",
            'software engineer': "Focus on programming depth, system design, API development, and scalable architecture.",
        }
        
        base_tip = base_tips.get(title_category, "Emphasize relevant technical skills and measurable project outcomes.")
        
        # Add cloud-specific guidance
        if 'azure' in desc_lower and any('Azure' in s for s in matching_skills):
            base_tip += " Prioritize Azure experience and certifications."
        elif 'aws' in desc_lower and any('Aws' in s for s in matching_skills):
            base_tip += " Highlight AWS projects and multi-cloud architecture."
        elif 'gcp' in desc_lower and any('Gcp' in s for s in matching_skills):
            base_tip += " Feature GCP experience and cloud-native solutions."
        
        # Add newcomer-specific guidance
        if penalties > 1.5:
            base_tip += " CRITICAL: Emphasize current local presence, any local credentials/education, and remote delivery success. Prove work is location-independent."
        elif penalties > 0.5:
            base_tip += " Add local presence information and emphasize remote work track record."
        
        # Consulting advantage
        if 'contract' in desc_lower or 'consult' in desc_lower:
            if self.candidate_profile.get('consulting_background', False):
                base_tip += " Highlight consulting experience and ability to deliver independently."
        
        return base_tip

    def score_job(self, job_row: pd.Series) -> Dict[str, Any]:
        """
        Score a single job posting.
        
        Args:
            job_row: Pandas Series containing job data with fields:
                    - title: job title
                    - description: job description
                    - company: company name
                    - company_num_employees: company size
                    - is_remote: remote work flag
                    
        Returns:
            Dict with match_score, matching_skills, missing_skills, 
            match_rationale, and cv_tip
        """
        title = str(job_row.get('title', '')).lower()
        description = str(job_row.get('description', '')).lower()
        company = str(job_row.get('company', 'Unknown'))
        company_size = str(job_row.get('company_num_employees', ''))
        is_remote = str(job_row.get('is_remote', ''))
        
        # Extract skills
        matching_skills, missing_skills = self.extract_skills(description)
        
        # Calculate score components
        title_score, title_category = self.calculate_title_score(title)
        skill_score = self.calculate_skill_score(matching_skills, description)
        barrier_penalty = self.calculate_barrier_penalties(description, company_size)
        entry_bonus = self.calculate_entry_advantages(description, is_remote)
        seniority_adj = self.calculate_seniority_adjustment(title, description)
        
        # Calculate final score
        raw_score = 1 + title_score + skill_score + entry_bonus + seniority_adj - barrier_penalty
        final_score = min(10, max(1, round(raw_score)))
        
        # Generate outputs
        rationale = self.generate_rationale(
            final_score, title_category, len(matching_skills), 
            barrier_penalty, entry_bonus, company
        )
        cv_tip = self.generate_cv_tip(
            title, description, title_category, 
            matching_skills, barrier_penalty
        )
        
        return {
            'match_score': final_score,
            'matching_skills': sorted(matching_skills),
            'missing_skills': sorted(missing_skills),
            'match_rationale': rationale,
            'cv_tip': cv_tip
        }

    def score_jobs_batch(self, jobs_df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Score multiple jobs at once.
        
        Args:
            jobs_df: DataFrame with job postings
            
        Returns:
            List of scoring results
        """
        results = []
        for idx, row in jobs_df.iterrows():
            result = self.score_job(row)
            results.append(result)
        return results


# Example usage
if __name__ == "__main__":
    # Example with custom profile
    my_profile = {
        'core_skills': {
            'python': 5, 'sql': 5, 'databricks': 4, 'azure': 5
        },
        'secondary_skills': {
            'docker': 3, 'terraform': 3
        },
        'missing_skills': {
            'kubernetes': 0, 'airflow': 0
        },
        'experience_years': 5,
        'is_senior': True,
        'is_newcomer': False,
        'consulting_background': False
    }
    
    scorer = JobMatchScorer(my_profile)
    
    # Example job
    job_data = pd.Series({
        'title': 'Senior Data Engineer',
        'description': 'Looking for a data engineer with Python, SQL, and Azure experience. Must build ETL pipelines using Databricks.',
        'company': 'TechCorp',
        'company_num_employees': '1000-5000',
        'is_remote': 'True'
    })
    
    result = scorer.score_job(job_data)
    print(f"Match Score: {result['match_score']}/10")
    print(f"Matching Skills: {result['matching_skills']}")
    print(f"Rationale: {result['match_rationale']}")
