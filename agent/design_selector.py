"""
Design Selector for PowerPoint Agent.
Intelligently selects templates, color schemes, and design elements.
"""

import json
import random
from typing import Dict, List, Any, Tuple


class DesignSelector:
    """Selects optimal design elements for presentations."""
    
    def __init__(self, config_path: str = None):
        """Initialize the design selector with configuration."""
        if config_path:
            with open(config_path, 'r') as f:
                self.config = json.load(f)
        else:
            # Default configuration
            self.config = {
                "content_types": {
                    "business": {
                        "preferred_color_schemes": ["modern_blue", "corporate_gray"],
                        "preferred_templates": ["title_slide", "key_metrics_dashboard", "two_column_text"]
                    },
                    "educational": {
                        "preferred_color_schemes": ["elegant_green", "modern_blue"],
                        "preferred_templates": ["title_slide", "text_with_image", "process_flow"]
                    },
                    "creative": {
                        "preferred_color_schemes": ["warm_red", "modern_blue"],
                        "preferred_templates": ["title_slide", "full_image_slide", "quote_testimonial"]
                    },
                    "technical": {
                        "preferred_color_schemes": ["corporate_gray", "modern_blue"],
                        "preferred_templates": ["title_slide", "two_column_text", "data_table_slide"]
                    }
                },
                "slide_templates_mapping": {
                    "title": ["title_slide"],
                    "content": ["text_with_image", "two_column_text", "three_column_layout"],
                    "metrics": ["key_metrics_dashboard"],
                    "comparison": ["before_after_comparison", "chart_comparison"],
                    "process": ["process_flow", "timeline_slide"],
                    "data": ["data_table_slide", "chart_comparison"],
                    "team": ["team_introduction"],
                    "quote": ["quote_testimonial"],
                    "section": ["chapter_intro"],
                    "closing": ["thank_you_slide"],
                    "agenda": ["agenda_slide"]
                }
            }
    
    def select_color_scheme(self, content_type: str, preference: str = None) -> str:
        """
        Select optimal color scheme based on content type.
        
        Args:
            content_type: Type of content (business, educational, creative, technical)
            preference: Optional user preference for color scheme
            
        Returns:
            Selected color scheme name
        """
        if preference and preference in ["modern_blue", "corporate_gray", "elegant_green", "warm_red"]:
            return preference
        
        # Get preferred schemes for content type
        content_config = self.config["content_types"].get(content_type, 
                                                          self.config["content_types"]["business"])
        preferred_schemes = content_config.get("preferred_color_schemes", ["modern_blue"])
        
        # Return first preferred scheme
        return preferred_schemes[0]
    
    def select_template_for_slide(self, slide: Dict, content_type: str) -> str:
        """
        Select optimal template for a specific slide.
        
        Args:
            slide: Slide data dictionary
            content_type: Type of content
            
        Returns:
            Template ID
        """
        slide_type = slide.get("type", "content")
        
        # Get templates for this slide type
        templates = self.config["slide_templates_mapping"].get(slide_type, ["text_with_image"])
        
        # For content slides, choose based on content structure
        if slide_type == "content":
            if "bullets" in slide:
                # Bullet points - use text-focused templates
                if len(slide["bullets"]) <= 3:
                    templates = ["two_column_text", "text_with_image"]
                else:
                    templates = ["two_column_text", "agenda_slide"]
            elif "content" in slide:
                # Paragraph content
                content_length = len(slide["content"])
                if content_length > 500:
                    templates = ["two_column_text"]
                else:
                    templates = ["text_with_image", "two_column_text"]
            
            # Check for special keywords
            title = slide.get("title", "").lower()
            if any(word in title for word in ["metric", "kpi", "performance", "result"]):
                templates = ["key_metrics_dashboard"]
            elif any(word in title for word in ["compare", "comparison", "vs", "versus", "before", "after"]):
                templates = ["before_after_comparison", "chart_comparison"]
            elif any(word in title for word in ["process", "flow", "step", "stage"]):
                templates = ["process_flow", "timeline_slide"]
            elif any(word in title for word in ["team", "people", "member", "staff"]):
                templates = ["team_introduction"]
            elif any(word in title for word in ["quote", "testimonial", "feedback"]):
                templates = ["quote_testimonial"]
        
        # Return first template (or random if multiple)
        return templates[0] if len(templates) == 1 else random.choice(templates)
    
    def create_design_plan(self, structured_content: Dict, style_preference: str = None) -> Dict:
        """
        Create a complete design plan for the presentation.
        
        Args:
            structured_content: Structured content from ContentAnalyzer
            style_preference: Optional style preference
            
        Returns:
            Design plan dictionary
        """
        content_type = structured_content.get("content_type", "business")
        slides = structured_content.get("slides", [])
        
        # Select color scheme
        color_scheme = self.select_color_scheme(content_type, style_preference)
        
        # Select templates for each slide
        slide_designs = []
        for i, slide in enumerate(slides):
            template_id = self.select_template_for_slide(slide, content_type)
            
            slide_design = {
                "slide_index": i,
                "template_id": template_id,
                "color_scheme": color_scheme,
                "slide_data": slide,
                "enhancements": self._get_slide_enhancements(slide, template_id)
            }
            slide_designs.append(slide_design)
        
        return {
            "color_scheme": color_scheme,
            "content_type": content_type,
            "total_slides": len(slides),
            "slide_designs": slide_designs,
            "theme": self._get_theme_settings(content_type, color_scheme)
        }
    
    def _get_slide_enhancements(self, slide: Dict, template_id: str) -> Dict:
        """Get enhancement settings for a slide."""
        enhancements = {
            "use_gradient_background": True,
            "add_shadows": True,
            "add_animations": False,  # Keep false for now
            "use_icons": False  # Keep false as per requirements
        }
        
        # Adjust based on slide type
        slide_type = slide.get("type", "content")
        
        if slide_type == "title":
            enhancements["use_gradient_background"] = True
            enhancements["add_shadows"] = True
        elif slide_type == "closing":
            enhancements["use_gradient_background"] = True
        
        return enhancements
    
    def _get_theme_settings(self, content_type: str, color_scheme: str) -> Dict:
        """Get theme settings for the presentation."""
        # Font settings based on content type
        font_settings = {
            "business": {
                "title_font": "Segoe UI",
                "body_font": "Segoe UI",
                "title_size": 44,
                "body_size": 18
            },
            "educational": {
                "title_font": "Segoe UI",
                "body_font": "Segoe UI",
                "title_size": 40,
                "body_size": 20
            },
            "creative": {
                "title_font": "Segoe UI",
                "body_font": "Segoe UI",
                "title_size": 48,
                "body_size": 18
            },
            "technical": {
                "title_font": "Segoe UI",
                "body_font": "Segoe UI",
                "title_size": 36,
                "body_size": 16
            }
        }
        
        return {
            "fonts": font_settings.get(content_type, font_settings["business"]),
            "color_scheme": color_scheme,
            "spacing": {
                "title_margin": 0.5,
                "content_margin": 1.0,
                "bullet_spacing": 0.3
            }
        }
    
    def get_layout_recommendations(self, slide: Dict) -> Dict:
        """Get layout recommendations for a slide."""
        recommendations = {
            "layout_type": "standard",
            "columns": 1,
            "use_images": False,
            "use_charts": False
        }
        
        # Analyze slide content
        if "bullets" in slide:
            bullet_count = len(slide["bullets"])
            if bullet_count > 6:
                recommendations["columns"] = 2
                recommendations["layout_type"] = "two_column"
            elif bullet_count <= 3:
                recommendations["use_images"] = True
                recommendations["layout_type"] = "text_with_image"
        
        # Check for data/metrics
        title = slide.get("title", "").lower()
        content = slide.get("content", "").lower()
        
        if any(word in title or word in content for word in ["data", "chart", "graph", "metric", "statistic"]):
            recommendations["use_charts"] = True
        
        return recommendations
    
    def optimize_text_layout(self, text: str, max_length: int = 500) -> Dict:
        """Optimize text layout for readability."""
        text_length = len(text)
        
        optimization = {
            "font_size": 18,
            "line_spacing": 1.2,
            "needs_splitting": False,
            "recommended_columns": 1
        }
        
        if text_length > max_length:
            optimization["needs_splitting"] = True
            optimization["recommended_columns"] = 2
            optimization["font_size"] = 16
        elif text_length > max_length * 1.5:
            optimization["needs_splitting"] = True
            optimization["recommended_columns"] = 2
            optimization["font_size"] = 14
        
        return optimization
