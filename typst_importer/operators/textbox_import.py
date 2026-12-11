import bpy
from pathlib import Path
import tempfile
import time

from ..typst_to_svg import typst_to_blender_curves


DEFAULT_CUSTOM_HEADER = """#set page(width: auto, height: auto, margin: 0cm, fill: none)
#set text(size: 50pt)
"""


class ImportFromTextboxOperator(bpy.types.Operator):
    """Base operator for importing from the textbox"""
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        # Get the textbox content
        text_content = context.scene.typst_text
        if not text_content.strip():
            self.report({"WARNING"}, "Textbox is empty")
            return {"CANCELLED"}

        # Get options from window manager
        wm = context.window_manager
        use_custom_header = getattr(wm, "typst_use_custom_header", False)
        origin_to_char = getattr(wm, "typst_origin_to_char", False)
        extrude = (
            getattr(wm, "typst_extrude_depth", 0.0)
            if getattr(wm, "typst_import_extruded", False)
            else 0.0
        )
        shade_auto_smooth = getattr(wm, "typst_shade_auto_smooth", False)
        material = getattr(context.scene, "typst_custom_material", None)

        # Apply custom header if checkbox is checked
        if use_custom_header:
            custom_header = getattr(wm, "typst_custom_header", DEFAULT_CUSTOM_HEADER)
            final_content = custom_header + text_content
        else:
            final_content = text_content

        # Write content to temporary file
        temp_dir = Path(tempfile.gettempdir())
        temp_file = temp_dir / "typst_textbox.txt"
        temp_file.write_text(final_content)

        # Start timer
        start_time = time.perf_counter()

        # Import based on subclass implementation
        try:
            collection = self.import_typst(
                temp_file,
                origin_to_char,
                extrude=extrude,
                shade_auto_smooth=shade_auto_smooth,
                material=material,
            )
            elapsed_time_ms = (time.perf_counter() - start_time) * 1000
            self.report(
                {"INFO"},
                f"🦢 Typst Importer: textbox content rendered in {elapsed_time_ms:.2f} ms as {collection.name}",
            )
            return {"FINISHED"}
        except Exception as e:
            self.report({"ERROR"}, f"Import failed: {str(e)}")
            return {"CANCELLED"}
        finally:
            # Clean up temporary file
            if temp_file.exists():
                temp_file.unlink()

    def import_typst(
        self,
        typst_file: Path,
        origin_to_char: bool = False,
        extrude: float = 0.0,
        shade_auto_smooth: bool = False,
        material=None,
    ):
        """Override in subclasses to specify import type"""
        raise NotImplementedError


class ImportFromTextboxAsCurveOperator(ImportFromTextboxOperator):
    """Import textbox content as curves"""
    bl_idname = "import_scene.import_textbox_curve"
    bl_label = "Import from Textbox as Curve"

    def import_typst(
        self,
        typst_file: Path,
        origin_to_char: bool = False,
        extrude: float = 0.0,
        shade_auto_smooth: bool = False,
        material=None,
    ):
        return typst_to_blender_curves(
            typst_file,
            convert_to_mesh=False,
            origin_to_char=origin_to_char,
            extrude=extrude,
            shade_auto_smooth=shade_auto_smooth,
            material=material,
            position=bpy.context.scene.cursor.location
        )


class ImportFromTextboxAsMeshOperator(ImportFromTextboxOperator):
    """Import textbox content as mesh"""
    bl_idname = "import_scene.import_textbox_mesh"
    bl_label = "Import from Textbox as Mesh"

    def import_typst(
        self,
        typst_file: Path,
        origin_to_char: bool = False,
        extrude: float = 0.0,
        shade_auto_smooth: bool = False,
        material=None,
    ):
        return typst_to_blender_curves(
            typst_file,
            convert_to_mesh=True,
            origin_to_char=origin_to_char,
            extrude=extrude,
            shade_auto_smooth=shade_auto_smooth,
            material=material,
            position=bpy.context.scene.cursor.location
        )


class ImportFromTextboxAsGreasePencilOperator(ImportFromTextboxOperator):
    """Import textbox content as native Blender 5.2 Grease Pencil objects"""
    bl_idname = "import_scene.import_textbox_grease_pencil"
    bl_label = "Import from Textbox as Grease Pencil"

    def import_typst(
        self,
        typst_file: Path,
        origin_to_char: bool = False,
        extrude: float = 0.0,
        shade_auto_smooth: bool = False,
        material=None,
    ):
        return typst_to_blender_curves(
            typst_file,
            convert_to_mesh=False,
            use_grease_pencil=True,
            origin_to_char=origin_to_char,
            position=bpy.context.scene.cursor.location
        )


class ImportFromTextboxAsUnfilledCurveOperator(ImportFromTextboxOperator):
    """Import textbox content as unfilled curves"""
    bl_idname = "import_scene.import_textbox_unfilled_curve"
    bl_label = "Import from Textbox as Unfilled Curve"

    def import_typst(
        self,
        typst_file: Path,
        origin_to_char: bool = False,
        extrude: float = 0.0,
        shade_auto_smooth: bool = False,
        material=None,
    ):
        return typst_to_blender_curves(
            typst_file,
            convert_to_mesh=False,
            convert_to_unfilled_path=True,
            origin_to_char=origin_to_char,
            extrude=extrude,
            shade_auto_smooth=shade_auto_smooth,
            material=material,
            position=bpy.context.scene.cursor.location
        )
