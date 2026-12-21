bl_info = {
    "name": "UVIMG NodeMaker",
    "author": "OpenAI",
    "version": (1, 2, 2),
    "blender": (3, 6, 0),
    "location": "3D Viewport > Sidebar > Material Tools",
    "description": "Add a connected UV Map and Image Texture node pair to every material on the active object",
    "category": "Material",
}

import json

import bpy
from bpy.props import EnumProperty, IntProperty, PointerProperty, StringProperty
from bpy.types import Image, Operator, Panel, PropertyGroup


CREATED_UV_MAPS_KEY = "uvimg_nodemaker_created_uv_maps"


def get_created_uv_map_names(mesh):
    raw_value = mesh.get(CREATED_UV_MAPS_KEY, "[]")
    try:
        names = json.loads(raw_value)
    except (TypeError, ValueError):
        return []
    return [name for name in names if isinstance(name, str)]


def remember_created_uv_map(mesh, uv_name):
    names = get_created_uv_map_names(mesh)
    if uv_name not in names:
        names.append(uv_name)
    mesh[CREATED_UV_MAPS_KEY] = json.dumps(names)


def uv_map_items(self, context):
    obj = context.active_object if context else None
    if obj and obj.type == "MESH" and obj.data:
        items = [
            (uv.name, uv.name, f"Use the existing UV map '{uv.name}'")
            for uv in obj.data.uv_layers
        ]
        if items:
            return items
    return [("__NONE__", "No UV maps available", "Create a UV map first")]


class MUVIN_Settings(PropertyGroup):
    uv_mode: EnumProperty(
        name="UV Map Source",
        items=[
            ("EXISTING", "Use Existing", "Use an existing UV map from the active object"),
            ("CREATE", "Create New", "Create a new UV map on the active object"),
        ],
        default="EXISTING",
    )
    existing_uv_map: EnumProperty(
        name="UV Map",
        description="UV map used by every newly added UV Map node",
        items=uv_map_items,
    )
    new_uv_name: StringProperty(
        name="New UV Map Name",
        default="UVMap_New",
    )

    image_mode: EnumProperty(
        name="Image Source",
        items=[
            ("CREATE", "Create New", "Create one new image and assign it to every new Image Texture node"),
            ("EXISTING", "Use Existing", "Assign an existing Blender image to every new Image Texture node"),
        ],
        default="CREATE",
    )
    existing_image: PointerProperty(
        name="Image",
        description="Existing image assigned to every newly added Image Texture node",
        type=Image,
    )
    image_name: StringProperty(
        name="Image Name",
        default="Material_Image",
    )
    image_width: IntProperty(
        name="Width",
        default=2048,
        min=1,
        max=32768,
    )
    image_height: IntProperty(
        name="Height",
        default=2048,
        min=1,
        max=32768,
    )


def unique_object_materials(obj):
    """Return assigned materials once each, preserving material-slot order."""
    materials = []
    seen = set()
    for slot in obj.material_slots:
        material = slot.material
        if material is None:
            continue
        key = material.as_pointer()
        if key not in seen:
            seen.add(key)
            materials.append(material)
    return materials


def find_node_pair_location(node_tree, pair_index):
    """Place new nodes to the left without moving any existing node."""
    if node_tree.nodes:
        left_edge = min(node.location.x for node in node_tree.nodes)
        top_edge = max(node.location.y for node in node_tree.nodes)
    else:
        left_edge = 0.0
        top_edge = 0.0

    # Offset repeated runs vertically so newly added pairs do not overlap.
    return left_edge - 620.0, top_edge - (pair_index * 260.0)


class MATERIAL_OT_add_uv_image_nodes_all(Operator):
    bl_idname = "material.add_uv_image_nodes_all"
    bl_label = "Add Nodes to All Materials"
    bl_description = "Add a UV Map and Image Texture node pair to every material assigned to the active object"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == "MESH" and context.mode == "OBJECT"

    def execute(self, context):
        obj = context.active_object
        settings = context.scene.muvin_settings
        materials = unique_object_materials(obj)

        if not materials:
            self.report({"ERROR"}, "The active object has no assigned materials")
            return {"CANCELLED"}

        # Validate and resolve the UV map before changing any material.
        if settings.uv_mode == "CREATE":
            uv_name = settings.new_uv_name.strip()
            if not uv_name:
                self.report({"ERROR"}, "Enter a name for the new UV map")
                return {"CANCELLED"}
            # Blender 5.2 may create the layer successfully but return None
            # from MeshUVLoopLayer.new(). Resolve the actual layer by comparing
            # names before and after the call instead of dereferencing the return.
            uv_layers = obj.data.uv_layers
            names_before = {uv.name for uv in uv_layers}
            new_uv = uv_layers.new(name=uv_name)

            if new_uv is not None:
                uv_name = new_uv.name
            else:
                names_after = [uv.name for uv in uv_layers]
                new_names = [name for name in names_after if name not in names_before]
                if not new_names:
                    self.report({"ERROR"}, "Blender could not create the new UV map")
                    return {"CANCELLED"}
                # Usually this is the requested name, or Blender's unique
                # suffixed name when that name already existed.
                uv_name = new_names[-1]

            remember_created_uv_map(obj.data, uv_name)
        else:
            uv_name = settings.existing_uv_map
            if uv_name == "__NONE__" or obj.data.uv_layers.get(uv_name) is None:
                self.report({"ERROR"}, "Select an existing UV map or choose Create New")
                return {"CANCELLED"}

        # Make the configured UV map active, whether it was selected or created.
        uv_index = obj.data.uv_layers.find(uv_name)
        if uv_index >= 0:
            obj.data.uv_layers.active_index = uv_index

        # Create or resolve one image, then reuse it for every new texture node.
        if settings.image_mode == "CREATE":
            image_name = settings.image_name.strip()
            if not image_name:
                self.report({"ERROR"}, "Enter an image name")
                return {"CANCELLED"}
            image = bpy.data.images.new(
                name=image_name,
                width=settings.image_width,
                height=settings.image_height,
                alpha=True,
            )
        else:
            image = settings.existing_image
            if image is None:
                self.report({"ERROR"}, "Select an existing image")
                return {"CANCELLED"}

        processed = 0
        skipped = []

        for material in materials:
            if material.library is not None:
                skipped.append(material.name)
                continue

            # Node use is required to add shader nodes. This does not delete or
            # reconnect any existing nodes or links.
            if not material.use_nodes:
                material.use_nodes = True

            node_tree = material.node_tree
            if node_tree is None:
                skipped.append(material.name)
                continue

            # Selection is stored per node tree. Clear it so only the pair made
            # by this execution remains selected in every processed material.
            for node in node_tree.nodes:
                node.select = False

            # Count previous add-on pairs only to keep repeated executions tidy.
            pair_index = sum(
                1
                for node in node_tree.nodes
                if node.get("muvin_created") and node.bl_idname == "ShaderNodeUVMap"
            )
            x, y = find_node_pair_location(node_tree, pair_index)

            uv_node = node_tree.nodes.new("ShaderNodeUVMap")
            uv_node.label = f"UV: {uv_name}"
            uv_node.uv_map = uv_name
            uv_node.location = (x, y)
            uv_node["muvin_created"] = True

            image_node = node_tree.nodes.new("ShaderNodeTexImage")
            image_node.label = image.name
            image_node.image = image
            image_node.location = (x + 230.0, y)
            image_node["muvin_created"] = True

            # This is the only link created. Existing links are never touched.
            node_tree.links.new(uv_node.outputs["UV"], image_node.inputs["Vector"])

            uv_node.select = True
            image_node.select = True
            node_tree.nodes.active = image_node
            processed += 1

        if processed == 0:
            self.report({"ERROR"}, "No editable materials could be processed")
            return {"CANCELLED"}

        message = (
            f"Added UV Map + Image Texture nodes to {processed} material(s) "
            f"using '{uv_name}' and '{image.name}'."
        )
        if skipped:
            message += f" Skipped {len(skipped)} linked or unavailable material(s)."
        self.report({"INFO"}, message)
        return {"FINISHED"}


class MATERIAL_OT_delete_created_uv_image_nodes(Operator):
    bl_idname = "material.delete_created_uv_image_nodes"
    bl_label = "Delete Add-on Nodes"
    bl_description = "Remove only UV Map and Image Texture nodes previously created by this add-on"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == "MESH" and context.mode == "OBJECT"

    def execute(self, context):
        obj = context.active_object
        materials = unique_object_materials(obj)
        removed = 0
        skipped = 0

        for material in materials:
            if material.library is not None or not material.use_nodes:
                skipped += 1 if material.library is not None else 0
                continue

            node_tree = material.node_tree
            if node_tree is None:
                continue

            created_nodes = [
                node
                for node in node_tree.nodes
                if node.get("muvin_created", False)
                and node.bl_idname in {"ShaderNodeUVMap", "ShaderNodeTexImage"}
            ]
            for node in created_nodes:
                node_tree.nodes.remove(node)
                removed += 1

        if removed == 0:
            self.report({"INFO"}, "No nodes created by this add-on were found")
            return {"CANCELLED"}

        message = f"Deleted {removed} add-on-created node(s)."
        if skipped:
            message += f" Skipped {skipped} linked material(s)."
        self.report({"INFO"}, message)
        return {"FINISHED"}


class MESH_OT_delete_created_uv_maps(Operator):
    bl_idname = "mesh.delete_created_uv_maps"
    bl_label = "Delete Add-on UV Maps"
    bl_description = "Strictly remove only UV maps tracked when this add-on created them"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == "MESH" and context.mode == "OBJECT"

    def execute(self, context):
        mesh = context.active_object.data
        tracked_names = get_created_uv_map_names(mesh)

        # Strict safety rule: only exact names recorded when this add-on created
        # a UV map are eligible. Never guess from prefixes or numbered names.
        if not tracked_names:
            self.report({"INFO"}, "No tracked UV maps created by this add-on were found")
            return {"CANCELLED"}

        removed = 0
        missing = 0
        for uv_name in tracked_names:
            uv_layer = mesh.uv_layers.get(uv_name)
            if uv_layer is None:
                missing += 1
                continue
            mesh.uv_layers.remove(uv_layer)
            removed += 1

        if CREATED_UV_MAPS_KEY in mesh:
            del mesh[CREATED_UV_MAPS_KEY]

        if removed == 0:
            self.report({"INFO"}, "Tracked UV maps were already removed or renamed")
            return {"CANCELLED"}

        message = f"Deleted {removed} strictly tracked add-on UV map(s)."
        if missing:
            message += f" Preserved all other UV maps; {missing} tracked name(s) were missing."
        self.report({"INFO"}, message)
        return {"FINISHED"}


class VIEW3D_PT_material_uv_image_nodes(Panel):
    bl_label = "UVIMG NodeMaker"
    bl_idname = "VIEW3D_PT_material_uv_image_nodes"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Material Tools"

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == "MESH"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.muvin_settings
        obj = context.active_object

        material_count = len(unique_object_materials(obj))
        layout.label(text=f"Assigned materials: {material_count}", icon="MATERIAL")

        uv_box = layout.box()
        uv_box.label(text="UV Map", icon="GROUP_UVS")
        uv_box.prop(settings, "uv_mode", expand=True)
        if settings.uv_mode == "EXISTING":
            uv_box.prop(settings, "existing_uv_map")
        else:
            uv_box.prop(settings, "new_uv_name")

        image_box = layout.box()
        image_box.label(text="Image", icon="IMAGE_DATA")
        image_box.prop(settings, "image_mode", expand=True)
        if settings.image_mode == "EXISTING":
            image_box.template_ID(settings, "existing_image", open="image.open")
        else:
            image_box.prop(settings, "image_name")
            row = image_box.row(align=True)
            row.prop(settings, "image_width")
            row.prop(settings, "image_height")

        layout.separator()
        layout.operator(
            MATERIAL_OT_add_uv_image_nodes_all.bl_idname,
            icon="NODETREE",
        )
        layout.operator(
            MATERIAL_OT_delete_created_uv_image_nodes.bl_idname,
            icon="TRASH",
        )
        layout.operator(
            MESH_OT_delete_created_uv_maps.bl_idname,
            icon="GROUP_UVS",
        )
        layout.label(text="Original nodes and UV maps are preserved", icon="LOCKED")


classes = (
    MUVIN_Settings,
    MATERIAL_OT_add_uv_image_nodes_all,
    MATERIAL_OT_delete_created_uv_image_nodes,
    MESH_OT_delete_created_uv_maps,
    VIEW3D_PT_material_uv_image_nodes,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.muvin_settings = PointerProperty(type=MUVIN_Settings)


def unregister():
    del bpy.types.Scene.muvin_settings
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
