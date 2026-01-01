#!/usr/bin/env python3
"""
PDF Generator for Rock Restoration Conservation Plans
Creates downloadable PDF reports with all chemicals, quantities, and procedures.
"""

import os
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    # Don't log warning here - let the caller handle it


class ConservationPlanPDF:
    """Generate PDF conservation plans for rock restoration."""
    
    def __init__(self):
        """Initialize PDF generator."""
        if not REPORTLAB_AVAILABLE:
            raise ImportError("reportlab is required. Install with: pip install reportlab")
        
        try:
            self.styles = getSampleStyleSheet()
            self._setup_custom_styles()
        except Exception as e:
            logger.error(f"Failed to initialize PDF styles: {e}")
            raise
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles."""
        # Title style
        if 'CustomTitle' not in self.styles.byName:
            self.styles.add(ParagraphStyle(
                name='CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a472a'),
                spaceAfter=30,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            ))
        
        # Section heading
        if 'SectionHeading' not in self.styles.byName:
            self.styles.add(ParagraphStyle(
                name='SectionHeading',
                parent=self.styles['Heading2'],
                fontSize=16,
                textColor=colors.HexColor('#2d5016'),
                spaceAfter=12,
                spaceBefore=20,
                fontName='Helvetica-Bold'
            ))
        
        # Chemical name style
        if 'ChemicalName' not in self.styles.byName:
            self.styles.add(ParagraphStyle(
                name='ChemicalName',
                parent=self.styles['Normal'],
                fontSize=14,
                textColor=colors.HexColor('#0066cc'),
                fontName='Helvetica-Bold',
                spaceAfter=8
            ))
        
        # Normal text - check if exists, if so modify it, otherwise add
        if 'BodyText' in self.styles.byName:
            # Modify existing style
            body_style = self.styles['BodyText']
            body_style.fontSize = 11
            body_style.alignment = TA_JUSTIFY
            body_style.spaceAfter = 10
        else:
            # Add new style
            self.styles.add(ParagraphStyle(
                name='BodyText',
                parent=self.styles['Normal'],
                fontSize=11,
                alignment=TA_JUSTIFY,
                spaceAfter=10
            ))
    
    def generate_conservation_plan(
        self,
        output_path: Path,
        analysis_result: Dict[str, Any],
        ai_chemicals_list: Optional[List[Dict[str, Any]]] = None
    ) -> Path:
        """
        Generate a comprehensive conservation plan PDF.
        
        Args:
            output_path: Path where PDF will be saved
            analysis_result: Complete analysis result from pipeline
            ai_chemicals_list: Optional list of chemicals from AI enhancement
        
        Returns:
            Path to generated PDF file
        """
        logger.info(f"Generating conservation plan PDF: {output_path}")
        
        doc = SimpleDocTemplate(str(output_path), pagesize=letter)
        story = []
        
        # Title Page
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph("ROCK RESTORATION", self.styles['CustomTitle']))
        story.append(Paragraph("CONSERVATION PLAN", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.5*inch))
        
        # Project Information
        vision = analysis_result.get("vision_analysis", {})
        # Use manual rock_type from result if available, otherwise from vision analysis
        rock_type = analysis_result.get("rock_type") or vision.get("rock_type", "Unknown")
        if analysis_result.get("query"):
            story.append(Paragraph(f"<b>Project:</b> {analysis_result.get('query', 'N/A')}", self.styles['BodyText']))
        story.append(Paragraph(f"<b>Rock Type:</b> {rock_type.upper()}", self.styles['BodyText']))
        story.append(Paragraph(f"<b>Date:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.styles['BodyText']))
        story.append(Paragraph(f"<b>Image:</b> {Path(analysis_result.get('image_path', 'N/A')).name}", self.styles['BodyText']))
        story.append(PageBreak())
        
        # Executive Summary
        story.append(Paragraph("EXECUTIVE SUMMARY", self.styles['SectionHeading']))
        damage_type = vision.get("damage_type", "General deterioration")
        severity = vision.get("severity", 0.5)
        surface_area = vision.get("surface_area_cm2", 0)
        
        summary_text = f"""
        This conservation plan addresses {damage_type} on {rock_type} surface. 
        The estimated surface area is {surface_area:.2f} cm². 
        The severity level is {severity:.0%} ({'Minor' if severity < 0.3 else 'Moderate' if severity < 0.7 else 'Severe'}).
        """
        story.append(Paragraph(summary_text, self.styles['BodyText']))
        story.append(Spacer(1, 0.3*inch))
        
        # Chemicals List Section
        story.append(Paragraph("REQUIRED CHEMICALS & MATERIALS", self.styles['SectionHeading']))
        
        # Get chemicals from recommendations or AI enhancement
        recommendations = analysis_result.get("recommendations", {})
        chemicals_data = []
        seen_chemicals = set()
        
        # If AI provided chemicals list, use that (most comprehensive)
        if ai_chemicals_list:
            for chem in ai_chemicals_list:
                chem_name = chem.get("chemical_name", "").strip()
                if chem_name and chem_name.lower() not in seen_chemicals:
                    seen_chemicals.add(chem_name.lower())
                    chemicals_data.append([
                        chem_name,
                        chem.get("concentration", "N/A"),
                        f"{chem.get('quantity_ml', 'N/A')} ml" if isinstance(chem.get('quantity_ml'), (int, float)) else str(chem.get('quantity_ml', 'N/A')),
                        chem.get("purpose", "Restoration")
                    ])
        
        # Extract from recommendations
        if recommendations.get("chemical"):
            chem_name = recommendations.get("chemical") or recommendations.get("chemical_name", "")
            if chem_name and chem_name.lower() not in seen_chemicals:
                seen_chemicals.add(chem_name.lower())
                concentration = recommendations.get("concentration") or recommendations.get("recommended_concentration", "N/A")
                quantity = recommendations.get("quantity") or recommendations.get("quantity_ml", "N/A")
                chemicals_data.append([
                    chem_name,
                    concentration,
                    f"{quantity} ml" if isinstance(quantity, (int, float)) else str(quantity),
                    "Primary restoration chemical"
                ])
        
        # Extract ALL chemicals from knowledge base results
        knowledge = analysis_result.get("knowledge_search", {})
        if knowledge.get("results"):
            import re
            for result_item in knowledge.get("results", []):
                text = result_item.get("matched_text", "")
                section = result_item.get("section_title", "")
                
                # Extract all "Recommended Chemical:" mentions
                chem_patterns = [
                    r'Recommended Chemical[:\s]+([^\n]+)',
                    r'Chemical[:\s]+([^\n]+)',
                    r'Recommended Treatment[:\s]+([^\n]+)'
                ]
                
                for pattern in chem_patterns:
                    matches = re.finditer(pattern, text, re.IGNORECASE)
                    for match in matches:
                        chem = match.group(1).strip()
                        # Clean up (remove slashes, extra text)
                        chem = re.split(r'[/\n]', chem)[0].strip()
                        if chem and chem.lower() not in seen_chemicals and len(chem) > 2:
                            seen_chemicals.add(chem.lower())
                            
                            # Extract concentration
                            conc = "See procedure"
                            conc_patterns = [
                                r'Concentration[:\s]+([^\n]+)',
                                r'Safe Concentration[:\s]+([^\n]+)',
                                r'(\d+(?:\.\d+)?\s*(?:–|-|to)\s*\d+(?:\.\d+)?\s*%)',
                                r'(\d+(?:\.\d+)?\s*%)'
                            ]
                            for cp in conc_patterns:
                                conc_match = re.search(cp, text, re.IGNORECASE)
                                if conc_match:
                                    conc = conc_match.group(1).strip() if conc_match.lastindex else conc_match.group(0).strip()
                                    break
                            
                            # Extract dosage/quantity
                            dosage = "As needed"
                            dosage_patterns = [
                                r'Dosage Rule[:\s]+([^\n]+)',
                                r'(\d+\.?\d*)\s*(ml|mL)\s+per\s+(\d+\.?\d*)\s*(cm2|cm²)'
                            ]
                            for dp in dosage_patterns:
                                dosage_match = re.search(dp, text, re.IGNORECASE)
                                if dosage_match:
                                    if dosage_match.lastindex:
                                        dosage = dosage_match.group(0).strip()
                                    else:
                                        dosage = dosage_match.group(0).strip()
                                    break
                            
                            chemicals_data.append([chem, conc, dosage, section or "Restoration"])
        
        if chemicals_data:
            # Create chemicals table
            table_data = [["Chemical Name", "Concentration", "Quantity", "Purpose"]]
            table_data.extend(chemicals_data)
            
            chemicals_table = Table(table_data, colWidths=[2.5*inch, 1.5*inch, 1.2*inch, 1.8*inch])
            chemicals_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d5016')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
            ]))
            story.append(chemicals_table)
        else:
            story.append(Paragraph("No specific chemicals identified. Please consult with a restoration specialist.", self.styles['BodyText']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Detailed Procedures
        story.append(Paragraph("DETAILED PROCEDURES", self.styles['SectionHeading']))
        
        # Get procedure steps
        procedure_steps = recommendations.get("procedure_steps") or []
        if not procedure_steps and recommendations.get("ai_enhancement", {}).get("procedure_steps"):
            procedure_steps = recommendations["ai_enhancement"]["procedure_steps"]
        
        if procedure_steps:
            for i, step in enumerate(procedure_steps, 1):
                story.append(Paragraph(f"<b>Step {i}:</b> {step}", self.styles['BodyText']))
        else:
            # Extract from knowledge base - look for explicit procedures first
            found_procedure = False
            if knowledge.get("results"):
                for result in knowledge.get("results", [])[:5]:  # Check more results
                    text = result.get("matched_text", "")
                    section = result.get("section_title", "")
                    
                    # Look for explicit numbered procedures
                    if "Procedure:" in text:
                        found_procedure = True
                        story.append(Paragraph(f"<b>From {section}:</b>", self.styles['BodyText']))
                        
                        # Extract procedure lines - look for numbered steps
                        lines = text.split("\n")
                        in_procedure = False
                        for line in lines:
                            if "Procedure:" in line:
                                in_procedure = True
                                # Check if procedure text is on same line after "Procedure:"
                                proc_text = line.split("Procedure:", 1)[-1].strip()
                                if proc_text and not any(proc_text.startswith(f"{i}.") for i in range(1, 10)):
                                    # Single line procedure
                                    story.append(Paragraph(proc_text, self.styles['BodyText']))
                                continue
                            
                            if in_procedure:
                                line_stripped = line.strip()
                                # Match numbered steps (1., 2., etc.) or dash lists
                                if line_stripped and (
                                    any(line_stripped.startswith(f"{i}.") for i in range(1, 10)) or
                                    line_stripped.startswith("-") or
                                    (len(line_stripped) > 0 and line_stripped[0].isdigit() and "." in line_stripped[:3])
                                ):
                                    story.append(Paragraph(line_stripped, self.styles['BodyText']))
                                elif line_stripped and in_procedure and len(line_stripped) > 10:
                                    # Continuation of procedure step
                                    if not line_stripped.startswith("#") and not line_stripped.startswith("**"):
                                        story.append(Paragraph(line_stripped, self.styles['BodyText']))
                                elif not line_stripped and in_procedure:
                                    # Empty line might indicate end of procedure section
                                    # But continue to next non-empty line to catch multi-line procedures
                                    pass
                        if found_procedure:
                            break  # Found procedure, stop looking
            
            # If no explicit procedure found, build one from available information
            if not found_procedure:
                procedure_steps = []
                
                # Step 1: Preparation
                procedure_steps.append("Prepare the work area: Ensure good ventilation and protect surrounding surfaces.")
                
                # Step 2: Test
                procedure_steps.append("Test on a small, inconspicuous area first to ensure compatibility.")
                
                # Step 3: Surface preparation
                if recommendations.get("chemical"):
                    procedure_steps.append(f"Clean the surface: Remove loose dirt and debris using a soft brush or cloth.")
                
                # Step 4: Application
                chemical = recommendations.get("chemical") or "recommended treatment"
                concentration = recommendations.get("concentration") or recommendations.get("recommended_concentration")
                app_time = recommendations.get("application_time") or recommendations.get("application_time_min")
                
                if chemical and chemical != "exposure":
                    app_text = f"Apply {chemical}"
                    if concentration:
                        app_text += f" at {concentration} concentration"
                    if app_time:
                        app_text += f" and allow to work for {app_time} minutes"
                    else:
                        app_text += " according to manufacturer instructions"
                    app_text += "."
                    procedure_steps.append(app_text)
                else:
                    # Extract from knowledge base
                    if knowledge.get("results"):
                        for result in knowledge.get("results", [])[:1]:  # Use first result
                            text = result.get("matched_text", "")
                            # Look for treatment information
                            if "Recommended Chemical:" in text or "Recommended Treatment:" in text:
                                import re
                                chem_match = re.search(r'Recommended (?:Chemical|Treatment)[:\s]+([^\n]+)', text, re.IGNORECASE)
                                if chem_match:
                                    chem = chem_match.group(1).strip()
                                    conc_match = re.search(r'(?:Concentration|Safe Concentration)[:\s]+([^\n]+)', text, re.IGNORECASE)
                                    conc = conc_match.group(1).strip() if conc_match else None
                                    time_match = re.search(r'Application Time[:\s]+([^\n]+)', text, re.IGNORECASE)
                                    app_time = time_match.group(1).strip() if time_match else None
                                    
                                    app_text = f"Apply {chem}"
                                    if conc:
                                        app_text += f" at {conc} concentration"
                                    if app_time:
                                        app_text += f" and allow to work for {app_time}"
                                    app_text += "."
                                    procedure_steps.append(app_text)
                                    break
                
                # Step 5: Rinse/Remove
                if recommendations.get("chemical"):
                    procedure_steps.append("Rinse thoroughly with distilled water to remove all chemical residues.")
                else:
                    procedure_steps.append("Rinse thoroughly with distilled water to remove treatment residues.")
                
                # Step 6: Drying
                procedure_steps.append("Allow the stone to dry completely before any additional treatments.")
                
                # Step 7: Safety
                procedure_steps.append("Dispose of used materials safely and clean all tools properly.")
                
                # Display the built procedure
                for i, step in enumerate(procedure_steps, 1):
                    story.append(Paragraph(f"<b>Step {i}:</b> {step}", self.styles['BodyText']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Safety Warnings
        story.append(Paragraph("SAFETY WARNINGS & PRECAUTIONS", self.styles['SectionHeading']))
        safety_warnings = recommendations.get("safety_notes") or recommendations.get("safety_warnings") or []
        if recommendations.get("ai_enhancement", {}).get("safety_warnings"):
            safety_warnings.extend(recommendations["ai_enhancement"]["safety_warnings"])
        
        if safety_warnings:
            for warning in safety_warnings:
                story.append(Paragraph(f"⚠️ {warning}", self.styles['BodyText']))
        else:
            story.append(Paragraph("Always follow safety guidelines. Test chemicals on a small area first.", self.styles['BodyText']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Additional Information
        story.append(Paragraph("ADDITIONAL INFORMATION", self.styles['SectionHeading']))
        
        # Surface area and calculations
        if surface_area > 0:
            story.append(Paragraph(f"<b>Estimated Surface Area:</b> {surface_area:.2f} cm²", self.styles['BodyText']))
            story.append(Paragraph(f"<b>Estimated Surface Area:</b> {surface_area/10000:.2f} m²", self.styles['BodyText']))
        
        # Application time
        app_time = recommendations.get("application_time") or recommendations.get("application_time_min")
        if app_time:
            story.append(Paragraph(f"<b>Application Time:</b> {app_time} minutes", self.styles['BodyText']))
        
        # Confidence
        confidence = recommendations.get("confidence_score") or recommendations.get("confidence")
        if confidence:
            conf_str = f"{confidence:.0%}" if isinstance(confidence, (int, float)) else str(confidence)
            story.append(Paragraph(f"<b>Confidence Level:</b> {conf_str}", self.styles['BodyText']))
        
        # Knowledge sources
        if knowledge.get("results"):
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph("<b>Knowledge Sources:</b>", self.styles['BodyText']))
            for result in knowledge.get("results", [])[:3]:
                story.append(Paragraph(f"• {result.get('source_file', 'N/A')} - {result.get('section_title', 'N/A')}", self.styles['BodyText']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("This conservation plan is generated based on image analysis and knowledge base.", self.styles['BodyText']))
        story.append(Paragraph("For critical restoration projects, consult with a professional conservator.", self.styles['BodyText']))
        
        # Build PDF
        doc.build(story)
        logger.info(f"PDF generated successfully: {output_path}")
        return output_path

