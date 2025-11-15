"""
Content Analyzer for PowerPoint Agent.
Parses and structures user input into presentation-ready format.
"""

import re
import json
from typing import Dict, List, Any, Tuple


class ContentAnalyzer:
    """Analyzes and structures content for presentation generation."""
    
    def __init__(self, config_path: str = None):
        """Initialize the content analyzer with configuration."""
        if config_path:
            with open(config_path, 'r') as f:
                self.config = json.load(f)
        else:
            # Default configuration
            self.config = {
                "default_settings": {
                    "max_slides": 20,
                    "min_slides": 3,
                    "optimal_bullet_points": 5,
                    "max_bullet_points": 7
                }
            }
    
    def analyze_content(self, topic: str, content: Any, metadata: Dict = None) -> Dict:
        """
        Analyze and structure content for presentation.
        
        Args:
            topic: Main topic/title of the presentation
            content: Content in various formats (string, dict, list)
            metadata: Optional metadata (author, date, etc.)
            
        Returns:
            Structured content dictionary with slides
        """
        # Determine content type
        content_type = self._detect_content_type(topic, content)
        
        # Parse content based on type
        if isinstance(content, str):
            slides = self._parse_text_content(content)
        elif isinstance(content, dict):
            slides = self._parse_structured_content(content)
        elif isinstance(content, list):
            slides = self._parse_list_content(content)
        else:
            slides = [{"type": "content", "title": "Content", "content": str(content)}]
        
        # Add title slide
        title_slide = {
            "type": "title",
            "title": topic,
            "subtitle": metadata.get("subtitle", "") if metadata else "",
            "author": metadata.get("author", "") if metadata else ""
        }
        
        # Add closing slide if needed
        closing_slide = {
            "type": "closing",
            "title": "Thank You",
            "content": metadata.get("contact", "") if metadata else ""
        }
        
        # Combine all slides
        all_slides = [title_slide] + slides + [closing_slide]
        
        # Optimize slide count
        all_slides = self._optimize_slides(all_slides)
        
        return {
            "topic": topic,
            "content_type": content_type,
            "total_slides": len(all_slides),
            "slides": all_slides,
            "metadata": metadata or {}
        }
    
    def _detect_content_type(self, topic: str, content: Any) -> str:
        """Detect the type of content (business, educational, creative, technical)."""
        topic_lower = topic.lower()
        content_str = str(content).lower()
        
        # Keywords for different content types
        business_keywords = ["business", "revenue", "sales", "profit", "market", "strategy", 
                           "quarterly", "annual", "report", "proposal", "roi"]
        educational_keywords = ["learn", "tutorial", "course", "lesson", "training", 
                              "education", "teach", "study", "guide"]
        creative_keywords = ["creative", "design", "portfolio", "pitch", "innovation", 
                           "vision", "brand", "story"]
        technical_keywords = ["technical", "architecture", "system", "api", "code", 
                            "implementation", "specification", "documentation"]
        
        # Count keyword matches
        scores = {
            "business": sum(1 for kw in business_keywords if kw in topic_lower or kw in content_str),
            "educational": sum(1 for kw in educational_keywords if kw in topic_lower or kw in content_str),
            "creative": sum(1 for kw in creative_keywords if kw in topic_lower or kw in content_str),
            "technical": sum(1 for kw in technical_keywords if kw in topic_lower or kw in content_str)
        }
        
        # Return type with highest score, default to business
        max_score = max(scores.values())
        if max_score == 0:
            return "business"
        
        return max(scores.items(), key=lambda x: x[1])[0]
    
    def _parse_text_content(self, content: str) -> List[Dict]:
        """Parse plain text content into slides."""
        slides = []
        
        # Split by double newlines or section markers
        sections = re.split(r'\n\n+|(?:^|\n)(?:##?|Section|Chapter)\s+', content)
        sections = [s.strip() for s in sections if s.strip()]
        
        for section in sections:
            # Check if section has a title (first line)
            lines = section.split('\n')
            if not lines:
                continue
            
            # First line as title if it's short enough
            if len(lines[0]) < 100 and len(lines) > 1:
                title = lines[0].strip().rstrip(':')
                content_lines = lines[1:]
            else:
                title = "Content"
                content_lines = lines
            
            # Parse bullet points
            bullets = []
            current_text = []
            
            for line in content_lines:
                line = line.strip()
                if not line:
                    continue
                
                # Check if it's a bullet point
                if re.match(r'^[-•*]\s+', line) or re.match(r'^\d+\.\s+', line):
                    # Remove bullet marker
                    bullet = re.sub(r'^[-•*]\s+', '', line)
                    bullet = re.sub(r'^\d+\.\s+', '', bullet)
                    bullets.append(bullet)
                else:
                    current_text.append(line)
            
            # Create slide
            if bullets:
                slides.append({
                    "type": "content",
                    "title": title,
                    "bullets": bullets[:self.config["default_settings"]["max_bullet_points"]]
                })
            elif current_text:
                slides.append({
                    "type": "content",
                    "title": title,
                    "content": '\n'.join(current_text)
                })
        
        return slides
    
    def _parse_structured_content(self, content: Dict) -> List[Dict]:
        """Parse structured dictionary content into slides."""
        slides = []
        
        # Handle different structured formats
        if "slides" in content:
            # Already structured as slides
            return content["slides"]
        
        # Parse as sections
        for key, value in content.items():
            if isinstance(value, list):
                # List of bullet points
                slides.append({
                    "type": "content",
                    "title": key.replace('_', ' ').title(),
                    "bullets": value[:self.config["default_settings"]["max_bullet_points"]]
                })
            elif isinstance(value, dict):
                # Nested structure
                if "title" in value and "content" in value:
                    slides.append({
                        "type": "content",
                        "title": value["title"],
                        "content": value["content"] if isinstance(value["content"], str) else '\n'.join(value["content"])
                    })
                else:
                    # Convert dict to bullet points
                    bullets = [f"{k}: {v}" for k, v in value.items()]
                    slides.append({
                        "type": "content",
                        "title": key.replace('_', ' ').title(),
                        "bullets": bullets[:self.config["default_settings"]["max_bullet_points"]]
                    })
            else:
                # Simple key-value
                slides.append({
                    "type": "content",
                    "title": key.replace('_', ' ').title(),
                    "content": str(value)
                })
        
        return slides
    
    def _parse_list_content(self, content: List) -> List[Dict]:
        """Parse list content into slides."""
        slides = []
        
        for i, item in enumerate(content):
            if isinstance(item, dict):
                # Already structured
                slides.append(item)
            elif isinstance(item, str):
                # Parse as content
                if len(item) > 200:
                    # Long text, create separate slide
                    slides.append({
                        "type": "content",
                        "title": f"Section {i+1}",
                        "content": item
                    })
                else:
                    # Short text, could be bullet point
                    if not slides or "bullets" not in slides[-1]:
                        slides.append({
                            "type": "content",
                            "title": f"Section {i+1}",
                            "bullets": [item]
                        })
                    else:
                        slides[-1]["bullets"].append(item)
            else:
                slides.append({
                    "type": "content",
                    "title": f"Section {i+1}",
                    "content": str(item)
                })
        
        return slides
    
    def _optimize_slides(self, slides: List[Dict]) -> List[Dict]:
        """Optimize slide count and content distribution."""
        max_slides = self.config["default_settings"]["max_slides"]
        min_slides = self.config["default_settings"]["min_slides"]
        
        # If too many slides, combine some
        if len(slides) > max_slides:
            # Keep title and closing, combine middle slides
            title_slide = slides[0]
            closing_slide = slides[-1]
            content_slides = slides[1:-1]
            
            # Combine slides with similar titles or short content
            combined = []
            current_group = []
            
            for slide in content_slides:
                if len(current_group) < 2:
                    current_group.append(slide)
                else:
                    # Combine current group
                    combined.append(self._combine_slides(current_group))
                    current_group = [slide]
            
            if current_group:
                combined.append(self._combine_slides(current_group))
            
            slides = [title_slide] + combined[:max_slides-2] + [closing_slide]
        
        # If too few slides, ensure minimum
        if len(slides) < min_slides:
            # Add agenda slide after title
            if len(slides) >= 2:
                agenda_slide = {
                    "type": "agenda",
                    "title": "Agenda",
                    "bullets": [slide.get("title", f"Section {i}") 
                              for i, slide in enumerate(slides[1:-1], 1)]
                }
                slides.insert(1, agenda_slide)
        
        return slides
    
    def _combine_slides(self, slides: List[Dict]) -> Dict:
        """Combine multiple slides into one."""
        if len(slides) == 1:
            return slides[0]
        
        # Combine titles
        titles = [s.get("title", "") for s in slides if s.get("title")]
        combined_title = " & ".join(titles[:2]) if len(titles) > 1 else titles[0] if titles else "Content"
        
        # Combine content
        all_bullets = []
        all_content = []
        
        for slide in slides:
            if "bullets" in slide:
                all_bullets.extend(slide["bullets"])
            if "content" in slide:
                all_content.append(slide["content"])
        
        result = {
            "type": "content",
            "title": combined_title
        }
        
        if all_bullets:
            result["bullets"] = all_bullets[:self.config["default_settings"]["max_bullet_points"]]
        elif all_content:
            result["content"] = '\n\n'.join(all_content)
        
        return result
    
    def extract_key_points(self, content: str, max_points: int = 5) -> List[str]:
        """Extract key points from content text."""
        # Split into sentences
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 20]
        
        # Score sentences by importance (simple heuristic)
        scored = []
        for sentence in sentences:
            score = 0
            # Longer sentences might be more informative
            score += min(len(sentence) / 100, 2)
            # Sentences with numbers might be important
            if re.search(r'\d+', sentence):
                score += 1
            # Sentences with key action words
            if re.search(r'\b(important|key|critical|essential|significant)\b', sentence, re.I):
                score += 2
            
            scored.append((score, sentence))
        
        # Sort by score and take top points
        scored.sort(reverse=True, key=lambda x: x[0])
        return [s[1] for s in scored[:max_points]]
