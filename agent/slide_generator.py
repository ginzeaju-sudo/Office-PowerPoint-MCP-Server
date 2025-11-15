"""
Slide Generator for PowerPoint Agent.
Generates slides using MCP tools based on design plan.
"""

from typing import Dict, List, Any, Callable


class SlideGenerator:
    """Generates presentation slides using MCP tools."""
    
    def __init__(self, presentations: Dict, get_current_presentation_id: Callable):
        """
        Initialize the slide generator.
        
        Args:
            presentations: Global presentations dictionary
            get_current_presentation_id: Function to get current presentation ID
        """
        self.presentations = presentations
        self.get_current_presentation_id = get_current_presentation_id
    
    def generate_presentation(self, design_plan: Dict, presentation_id: str = None) -> Dict:
        """
        Generate a complete presentation based on design plan.
        
        Args:
            design_plan: Design plan from DesignSelector
            presentation_id: Optional presentation ID to use
            
        Returns:
            Generation result with presentation ID and slide indices
        """
        if presentation_id is None:
            presentation_id = self.get_current_presentation_id()
        
        if presentation_id not in self.presentations:
            return {
                "success": False,
                "error": "Presentation not found. Please create a presentation first."
            }
        
        prs = self.presentations[presentation_id]
        slide_designs = design_plan.get("slide_designs", [])
        color_scheme = design_plan.get("color_scheme", "modern_blue")
        
        generated_slides = []
        errors = []
        
        for slide_design in slide_designs:
            try:
                result = self._generate_slide(prs, slide_design, color_scheme)
                generated_slides.append(result)
            except Exception as e:
                errors.append({
                    "slide_index": slide_design.get("slide_index", -1),
                    "error": str(e)
                })
        
        return {
            "success": len(errors) == 0,
            "presentation_id": presentation_id,
            "total_slides": len(generated_slides),
            "generated_slides": generated_slides,
            "errors": errors if errors else None
        }
    
    def _generate_slide(self, prs: Any, slide_design: Dict, color_scheme: str) -> Dict:
        """
        Generate a single slide.
        
        Args:
            prs: Presentation object
            slide_design: Design specification for the slide
            color_scheme: Color scheme to use
            
        Returns:
            Result dictionary with slide information
        """
        from pptx.util import Inches, Pt
        from pptx.enum.text import PP_ALIGN
        
        slide_data = slide_design.get("slide_data", {})
        template_id = slide_design.get("template_id", "text_with_image")
        slide_type = slide_data.get("type", "content")
        enhancements = slide_design.get("enhancements", {})
        
        # Add slide with appropriate layout
        layout_index = self._get_layout_index(slide_type)
        slide = prs.slides.add_slide(prs.slide_layouts[layout_index])
        
        # Apply background if needed
        if enhancements.get("use_gradient_background", False):
            self._apply_gradient_background(slide, color_scheme)
        
        # Generate content based on slide type
        if slide_type == "title":
            self._generate_title_slide(slide, slide_data, color_scheme)
        elif slide_type == "closing":
            self._generate_closing_slide(slide, slide_data, color_scheme)
        elif slide_type == "agenda":
            self._generate_agenda_slide(slide, slide_data, color_scheme)
        else:
            self._generate_content_slide(slide, slide_data, template_id, color_scheme)
        
        return {
            "slide_index": len(prs.slides) - 1,
            "template_id": template_id,
            "slide_type": slide_type,
            "title": slide_data.get("title", "")
        }
    
    def _get_layout_index(self, slide_type: str) -> int:
        """Get layout index for slide type."""
        layout_map = {
            "title": 0,  # Title slide
            "closing": 0,  # Title slide layout
            "content": 1,  # Title and content
            "agenda": 1,  # Title and content
            "section": 2   # Section header (if available)
        }
        return layout_map.get(slide_type, 1)
    
    def _apply_gradient_background(self, slide: Any, color_scheme: str):
        """Apply gradient background to slide."""
        from pptx.util import Inches
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.dml.color import RGBColor
        
        # Color scheme mappings
        color_schemes = {
            "modern_blue": {
                "primary": RGBColor(0, 120, 215),
                "secondary": RGBColor(0, 176, 240)
            },
            "corporate_gray": {
                "primary": RGBColor(68, 68, 68),
                "secondary": RGBColor(128, 128, 128)
            },
            "elegant_green": {
                "primary": RGBColor(34, 139, 34),
                "secondary": RGBColor(144, 238, 144)
            },
            "warm_red": {
                "primary": RGBColor(178, 34, 34),
                "secondary": RGBColor(255, 99, 71)
            }
        }
        
        colors = color_schemes.get(color_scheme, color_schemes["modern_blue"])
        
        # Add a rectangle shape covering the entire slide
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0), Inches(0),
            Inches(10), Inches(7.5)
        )
        
        # Set fill to gradient
        fill = background.fill
        fill.gradient()
        fill.gradient_angle = 45.0
        
        # Set gradient stops
        fill.gradient_stops[0].color.rgb = colors["primary"]
        fill.gradient_stops[1].color.rgb = colors["secondary"]
        
        # Remove line
        background.line.fill.background()
        
        # Send to back
        slide.shapes._spTree.remove(background._element)
        slide.shapes._spTree.insert(2, background._element)
    
    def _generate_title_slide(self, slide: Any, slide_data: Dict, color_scheme: str):
        """Generate title slide content."""
        from pptx.util import Pt
        from pptx.enum.text import PP_ALIGN
        from pptx.dml.color import RGBColor
        
        # Set title
        if slide.shapes.title:
            title = slide.shapes.title
            title.text = slide_data.get("title", "Presentation Title")
            
            # Format title
            for paragraph in title.text_frame.paragraphs:
                paragraph.alignment = PP_ALIGN.CENTER
                for run in paragraph.runs:
                    run.font.size = Pt(44)
                    run.font.bold = True
                    run.font.name = "Segoe UI"
                    run.font.color.rgb = RGBColor(255, 255, 255)
        
        # Set subtitle if available
        subtitle_text = slide_data.get("subtitle", "")
        author_text = slide_data.get("author", "")
        
        if subtitle_text or author_text:
            # Find subtitle placeholder or create text box
            subtitle_shape = None
            for shape in slide.shapes:
                if hasattr(shape, "placeholder_format"):
                    if shape.placeholder_format.idx == 1:  # Subtitle placeholder
                        subtitle_shape = shape
                        break
            
            if subtitle_shape:
                combined_text = subtitle_text
                if author_text:
                    combined_text += f"\n{author_text}" if subtitle_text else author_text
                
                subtitle_shape.text = combined_text
                
                # Format subtitle
                for paragraph in subtitle_shape.text_frame.paragraphs:
                    paragraph.alignment = PP_ALIGN.CENTER
                    for run in paragraph.runs:
                        run.font.size = Pt(24)
                        run.font.name = "Segoe UI"
                        run.font.color.rgb = RGBColor(255, 255, 255)
    
    def _generate_closing_slide(self, slide: Any, slide_data: Dict, color_scheme: str):
        """Generate closing/thank you slide."""
        from pptx.util import Pt, Inches
        from pptx.enum.text import PP_ALIGN
        from pptx.dml.color import RGBColor
        
        # Set title
        if slide.shapes.title:
            title = slide.shapes.title
            title.text = slide_data.get("title", "Thank You")
            
            # Format title
            for paragraph in title.text_frame.paragraphs:
                paragraph.alignment = PP_ALIGN.CENTER
                for run in paragraph.runs:
                    run.font.size = Pt(44)
                    run.font.bold = True
                    run.font.name = "Segoe UI"
                    run.font.color.rgb = RGBColor(255, 255, 255)
        
        # Add contact info if provided
        contact_text = slide_data.get("content", "")
        if contact_text:
            # Create text box for contact info
            left = Inches(2)
            top = Inches(3.5)
            width = Inches(6)
            height = Inches(2)
            
            textbox = slide.shapes.add_textbox(left, top, width, height)
            text_frame = textbox.text_frame
            text_frame.text = contact_text
            
            # Format text
            for paragraph in text_frame.paragraphs:
                paragraph.alignment = PP_ALIGN.CENTER
                for run in paragraph.runs:
                    run.font.size = Pt(18)
                    run.font.name = "Segoe UI"
                    run.font.color.rgb = RGBColor(255, 255, 255)
    
    def _generate_agenda_slide(self, slide: Any, slide_data: Dict, color_scheme: str):
        """Generate agenda slide."""
        from pptx.util import Pt
        from pptx.enum.text import PP_ALIGN
        from pptx.dml.color import RGBColor
        
        # Set title
        if slide.shapes.title:
            title = slide.shapes.title
            title.text = slide_data.get("title", "Agenda")
            
            # Format title
            for paragraph in title.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(40)
                    run.font.bold = True
                    run.font.name = "Segoe UI"
        
        # Add agenda items
        bullets = slide_data.get("bullets", [])
        if bullets:
            # Find content placeholder
            content_shape = None
            for shape in slide.shapes:
                if hasattr(shape, "placeholder_format"):
                    if shape.placeholder_format.idx == 1:  # Content placeholder
                        content_shape = shape
                        break
            
            if content_shape:
                text_frame = content_shape.text_frame
                text_frame.clear()
                
                for bullet in bullets:
                    p = text_frame.add_paragraph()
                    p.text = bullet
                    p.level = 0
                    
                    # Format bullet
                    for run in p.runs:
                        run.font.size = Pt(20)
                        run.font.name = "Segoe UI"
    
    def _generate_content_slide(self, slide: Any, slide_data: Dict, template_id: str, color_scheme: str):
        """Generate content slide."""
        from pptx.util import Pt, Inches
        from pptx.enum.text import PP_ALIGN
        from pptx.dml.color import RGBColor
        
        # Set title
        if slide.shapes.title:
            title = slide.shapes.title
            title.text = slide_data.get("title", "Content")
            
            # Format title
            for paragraph in title.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(36)
                    run.font.bold = True
                    run.font.name = "Segoe UI"
        
        # Add content
        if "bullets" in slide_data:
            self._add_bullet_content(slide, slide_data["bullets"])
        elif "content" in slide_data:
            self._add_text_content(slide, slide_data["content"])
    
    def _add_bullet_content(self, slide: Any, bullets: List[str]):
        """Add bullet point content to slide."""
        from pptx.util import Pt
        
        # Find content placeholder
        content_shape = None
        for shape in slide.shapes:
            if hasattr(shape, "placeholder_format"):
                if shape.placeholder_format.idx == 1:  # Content placeholder
                    content_shape = shape
                    break
        
        if content_shape:
            text_frame = content_shape.text_frame
            text_frame.clear()
            
            for bullet in bullets:
                p = text_frame.add_paragraph()
                p.text = bullet
                p.level = 0
                
                # Format bullet
                for run in p.runs:
                    run.font.size = Pt(18)
                    run.font.name = "Segoe UI"
    
    def _add_text_content(self, slide: Any, content: str):
        """Add text content to slide."""
        from pptx.util import Pt, Inches
        
        # Find content placeholder or create text box
        content_shape = None
        for shape in slide.shapes:
            if hasattr(shape, "placeholder_format"):
                if shape.placeholder_format.idx == 1:  # Content placeholder
                    content_shape = shape
                    break
        
        if not content_shape:
            # Create text box
            left = Inches(1)
            top = Inches(2)
            width = Inches(8)
            height = Inches(4.5)
            content_shape = slide.shapes.add_textbox(left, top, width, height)
        
        text_frame = content_shape.text_frame
        text_frame.text = content
        
        # Format text
        for paragraph in text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(16)
                run.font.name = "Segoe UI"
