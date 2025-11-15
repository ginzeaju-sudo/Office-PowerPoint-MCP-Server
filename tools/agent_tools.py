"""
Agent Tools for MCP Server.
Provides MCP tool interface for the PowerPoint Agent.
"""

from typing import Dict, Any, List, Optional
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.ppt_agent import PPTAgent


def register_agent_tools(app, presentations, get_current_presentation_id):
    """
    Register agent tools with the MCP server.
    
    Args:
        app: FastMCP application instance
        presentations: Global presentations dictionary
        get_current_presentation_id: Function to get current presentation ID
    """
    
    # Initialize agent
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "agent", "agent_config.json")
    agent = PPTAgent(presentations, get_current_presentation_id, config_path)
    
    @app.tool()
    def create_presentation_with_agent(
        topic: str,
        content: str,
        style: str = "professional",
        color_scheme: str = None,
        author: str = "",
        subtitle: str = "",
        contact: str = "",
        presentation_id: str = None
    ) -> Dict:
        """
        Create a high-quality PowerPoint presentation using AI agent.
        
        This tool intelligently analyzes your content, selects optimal templates and designs,
        and generates a complete professional presentation automatically.
        
        Args:
            topic: Main topic/title of the presentation
            content: Content for the presentation. Can be:
                - Plain text with sections separated by double newlines
                - Bullet points (lines starting with -, •, or numbers)
                - Paragraphs of text
                - Mixed format
            style: Presentation style (professional, creative, minimal, corporate)
            color_scheme: Color scheme (modern_blue, corporate_gray, elegant_green, warm_red)
            author: Author name for title slide
            subtitle: Subtitle for title slide
            contact: Contact information for closing slide
            presentation_id: Optional presentation ID to use (uses current if not specified)
            
        Returns:
            Result dictionary with presentation details and generation status
            
        Example:
            create_presentation_with_agent(
                topic="Quarterly Business Review",
                content=\"\"\"
                Executive Summary
                Revenue increased by 15% compared to last quarter
                Customer satisfaction reached 94%
                
                Key Achievements
                - Launched 3 new product features
                - Expanded team by 12 professionals
                - Opened 2 new regional offices
                
                Future Goals
                Continue growth trajectory
                Focus on customer retention
                Invest in innovation
                \"\"\",
                style="professional",
                color_scheme="modern_blue",
                author="Leadership Team"
            )
        """
        # Prepare metadata
        metadata = {}
        if author:
            metadata["author"] = author
        if subtitle:
            metadata["subtitle"] = subtitle
        if contact:
            metadata["contact"] = contact
        
        # Create presentation using agent
        result = agent.create_presentation(
            topic=topic,
            content=content,
            style=style,
            color_scheme=color_scheme,
            metadata=metadata,
            presentation_id=presentation_id
        )
        
        return result
    
    @app.tool()
    def generate_presentation_from_outline(
        topic: str,
        outline: List[str],
        color_scheme: str = "modern_blue",
        author: str = "",
        subtitle: str = "",
        presentation_id: str = None
    ) -> Dict:
        """
        Generate a presentation from a simple outline/list of topics.
        
        Perfect for quickly creating presentations from a list of section titles
        or key points. The agent will automatically structure and design the slides.
        
        Args:
            topic: Main presentation title
            outline: List of section titles or key points (each becomes a slide)
            color_scheme: Color scheme (modern_blue, corporate_gray, elegant_green, warm_red)
            author: Author name for title slide
            subtitle: Subtitle for title slide
            presentation_id: Optional presentation ID to use
            
        Returns:
            Result dictionary with presentation details
            
        Example:
            generate_presentation_from_outline(
                topic="Product Launch Strategy",
                outline=[
                    "Market Analysis",
                    "Target Audience",
                    "Product Features",
                    "Pricing Strategy",
                    "Marketing Channels",
                    "Launch Timeline"
                ],
                color_scheme="modern_blue",
                author="Product Team"
            )
        """
        metadata = {}
        if author:
            metadata["author"] = author
        if subtitle:
            metadata["subtitle"] = subtitle
        
        result = agent.generate_from_outline(
            topic=topic,
            outline=outline,
            color_scheme=color_scheme,
            metadata=metadata,
            presentation_id=presentation_id
        )
        
        return result
    
    @app.tool()
    def analyze_presentation_content(
        topic: str,
        content: str
    ) -> Dict:
        """
        Analyze content and get structure recommendations without generating presentation.
        
        Use this to preview how the agent will structure your content before
        actually generating the presentation.
        
        Args:
            topic: Main topic/title
            content: Content to analyze
            
        Returns:
            Analysis result with content structure and recommendations
            
        Example:
            analyze_presentation_content(
                topic="Annual Report",
                content="Financial performance was strong this year..."
            )
        """
        result = agent.analyze_content_only(
            topic=topic,
            content=content
        )
        
        return result
    
    @app.tool()
    def enhance_presentation_with_agent(
        presentation_id: str = None,
        apply_theme: bool = True,
        color_scheme: str = "modern_blue",
        optimize_text: bool = True
    ) -> Dict:
        """
        Enhance an existing presentation with professional styling and optimization.
        
        Applies professional themes, optimizes text layout, and improves overall
        visual quality of an existing presentation.
        
        Args:
            presentation_id: ID of presentation to enhance (uses current if not specified)
            apply_theme: Whether to apply professional theme
            color_scheme: Color scheme to apply
            optimize_text: Whether to optimize text layout and sizing
            
        Returns:
            Result dictionary with enhancement details
            
        Example:
            enhance_presentation_with_agent(
                apply_theme=True,
                color_scheme="corporate_gray",
                optimize_text=True
            )
        """
        if presentation_id is None:
            presentation_id = get_current_presentation_id()
        
        result = agent.enhance_existing_presentation(
            presentation_id=presentation_id,
            apply_theme=apply_theme,
            color_scheme=color_scheme,
            optimize_text=optimize_text
        )
        
        return result
    
    @app.tool()
    def get_agent_capabilities() -> Dict:
        """
        Get information about the PowerPoint Agent's capabilities.
        
        Returns detailed information about what the agent can do, supported
        content types, color schemes, and input formats.
        
        Returns:
            Agent capabilities and information
        """
        return agent.get_agent_info()
