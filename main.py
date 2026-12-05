import bpy
import bmesh
import numpy as np
import mathutils
import math


print("PrinterCAD start");



def vectorToTuple( vector ):
    
    return ( vector[0], vector[1], vector[2] );

def check_vertex_on_face( vertex_coordinate_tuple, face_vert_tuple, face_normal_tuple, eps=1e-6):
    vertex_coordinate_vec = mathutils.Vector( vertex_coordinate_tuple );
    face_vert_vec = mathutils.Vector( face_vert_tuple );
    face_normal_vec = mathutils.Vector( face_normal_tuple );
        
    vec = vertex_coordinate_vec - face_vert_vec;

    return abs( vec.dot( face_normal_vec ) ) < eps;


def create_equidistant_points( division_point_num ):
    res = False;
    
    active_obj = bpy.context.active_object
        
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)

        
        selected_edges = [edge for edge in bm.edges if edge.select]
        
        new_ver_index_arr = [];
        
        for value in selected_edges:
        
            #
            value.verts[0].select_set(False);
            value.verts[1].select_set(False);
            value.select_set(False);

            bm.select_history.clear();    
            
            #
            geom = bmesh.ops.subdivide_edges( bm, edges = [value], cuts = division_point_num )
            
            
            new_ver_index_arr = new_ver_index_arr + [v.index for v in geom["geom_split"] if isinstance(v, bmesh.types.BMVert)]
            
        
        for v in bm.verts:
        
            if v.index in new_ver_index_arr:
                v.select_set(True);
            else:
                v.select_set(False);
                
        #        
        bpy.context.tool_settings.mesh_select_mode = (True, False, False)
            
        #
        bmesh.update_edit_mesh(active_obj.data)

        

    res = True;                                          
    
    
    return res;
    
#res = create_equidistant_points( 2 );    
#print(res);

def get_edges_length( ):
    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
                
        selected_edge_with_length_arr = [];
        for edge in bm.edges:
            if edge.select :
                temp_length = ( edge.verts[1].co - edge.verts[0].co ).length;
                
                selected_edge_with_length_arr.append( ( edge, temp_length ) );
        
        return selected_edge_with_length_arr;
    

def set_edges_length( length, is_flip_direction_bool, move_both_end_bool = False ):
    
    res = False;
    
    active_obj = bpy.context.active_object

        
    if active_obj.mode == "EDIT":
        
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        selected_face_arr = [ face for face in bm.faces if face.select ];
        
        selected_face_arr_length = len(selected_face_arr);
        
        selected_face_0_vert_tuple = None;
        selected_face_0_normal_tupe = None;
        if selected_face_arr_length == 1:
            
            selected_face_0_vert_tuple =  vectorToTuple( selected_face_arr[0].verts[0].co );
            selected_face_0_normal_tuple = vectorToTuple( selected_face_arr[0].normal );
            
        
        
        #
        selected_edge_arr = [];
        if selected_face_arr_length == 1:
            
            selected_edge_arr = [
                e for e in bm.edges
                if e.select and not any( f in [ selected_face_arr[0] ] for f in e.link_faces )
            ];
            
        else:
        
            selected_edge_arr = [ edge for edge in bm.edges if edge.select ];
        
        selected_edge_arr_length = len(selected_edge_arr);
        
        
        #
        if selected_edge_arr_length < 1:
            return res;
        
        for i in range( selected_edge_arr_length ): # each edge
            
            temp_edge = selected_edge_arr[i];
            
            if selected_face_arr_length == 1:
                
                
                if check_vertex_on_face( vectorToTuple( temp_edge.verts[0].co ), selected_face_0_vert_tuple, selected_face_0_normal_tuple ):
                    
                    temp_start_vert = temp_edge.verts[0];
                    temp_end_vert = temp_edge.verts[1];

                else:

                    temp_start_vert = temp_edge.verts[1];
                    temp_end_vert = temp_edge.verts[0];
                
            else:
                temp_start_vert = temp_edge.verts[0];
                temp_end_vert = temp_edge.verts[1];
        
            
            
            if is_flip_direction_bool:
                temp_vert = temp_start_vert;
                temp_start_vert = temp_end_vert;
                temp_end_vert = temp_vert;
            
                
            
            #
            if move_both_end_bool:
                need_move_length = ( length - ( temp_end_vert.co - temp_start_vert.co ).length ) / 2;
                
                new_start_vec = temp_start_vert.co + ( temp_start_vert.co - temp_end_vert.co ).normalized() * need_move_length;
                new_end_vec = temp_end_vert.co + ( temp_end_vert.co - temp_start_vert.co ).normalized() * need_move_length;
                
                temp_start_vert.co = mathutils.Vector( new_start_vec );
                temp_end_vert.co = mathutils.Vector( new_end_vec );
                
            else:
                temp_direction_vector = ( temp_end_vert.co - temp_start_vert.co ).normalized();
                
                temp_end_vector = temp_start_vert.co + temp_direction_vector * length;
                
                temp_end_vert.co = mathutils.Vector( temp_end_vector );

    
        #
        bmesh.update_edit_mesh( active_obj.data );

        
    res = True;                                          
    
    
    return res;
    
    
#set_edges_length( 3, False );



def get_edges_angle():
    
    res = False;
    
    active_obj = bpy.context.active_object
        
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
    
        selected_edges = [ edge for edge in bm.edges if edge.select ]

        if len(selected_edges) == 2:
            edge1 = selected_edges[0]
            edge2 = selected_edges[1]

            common_vertex = None
            for v in edge1.verts:
                if v in edge2.verts:
                    common_vertex = v
                    break;

            if common_vertex:
                vertex1 = edge1.other_vert(common_vertex)
                vertex2 = edge2.other_vert(common_vertex)

                vec1 =  vertex1.co - common_vertex.co
                vec2 = vertex2.co - common_vertex.co

                angle_rad = vec1.angle(vec2)

                angle_deg = math.degrees(angle_rad)
                
                #
                res = angle_deg;

    
    return res;
 
 
#res = get_edges_angle();
#print(res);


def get_vertices_angle():
    
    
    res = False;
    
    active_obj = bpy.context.active_object
    
    mesh = bpy.types.Mesh;
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        

        selected_vertex_arr = [ v for v in bm.select_history if isinstance(v, bmesh.types.BMVert) ]
        
        if len( selected_vertex_arr ) >= 3:
            
            vertex1 = selected_vertex_arr[-3];
            common_vertex = selected_vertex_arr[-2];
            vertex2 = selected_vertex_arr[-1];

            vec1 =  vertex1.co - common_vertex.co
            vec2 = vertex2.co - common_vertex.co

            angle_rad = vec1.angle(vec2)

            angle_deg = math.degrees(angle_rad)
            
            #
            res = angle_deg;

    
    return res;


#res = get_vertices_angle(); 

#print(res);


def set_vertices_angle( thelta ):
    
    res = False;
    

    active_obj = bpy.context.active_object
    
    mesh = bpy.types.Mesh;
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        

        selected_vertex_arr = [ v for v in reversed(bm.select_history) if isinstance(v, bmesh.types.BMVert) ]

        selected_vertex_arr.reverse();
        
        if len( selected_vertex_arr ) >= 3:
            
            vertex1 = selected_vertex_arr[-3];
            common_vertex = selected_vertex_arr[-2];
            vertex2 = selected_vertex_arr[-1];

            vec1 = vertex1.co - common_vertex.co
            vec2 = vertex2.co - common_vertex.co
            
 
            #
            rotation_angle = math.radians( thelta )
            axis = vec1.cross( vec2 );
            
                        
            rotation_matrix = mathutils.Matrix.Rotation( rotation_angle, 4, axis );

            #
            rotated_vec = rotation_matrix @ vec1;

            #
            vertex2.co = common_vertex.co + vec2.length * rotated_vec.normalized();
            

            #
            bmesh.update_edit_mesh( active_obj.data );

        
            res = True; 
    
    return res;
    
    
#set_vertices_angle( 90 );

def set_vertices_length( length ):
    
    res = False;
    

    active_obj = bpy.context.active_object
    
    mesh = bpy.types.Mesh;
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        selected_vertex_arr = [ v for v in bm.select_history if isinstance(v, bmesh.types.BMVert) ]
    
      
        if len( selected_vertex_arr ) >= 2:
            
            vertex1 = selected_vertex_arr[-2];
            vertex2 = selected_vertex_arr[-1];
            
            #    
            temp_direction_vector = ( vertex2.co - vertex1.co ).normalized();
            
            temp_end_vector = vertex1.co + temp_direction_vector * length;
            
            vertex2.co = mathutils.Vector( temp_end_vector );

            #
            bmesh.update_edit_mesh( active_obj.data );
         
            res = True; 
    
    return res;

def get_vertices_length(  ):
    
    res = False;
    

    active_obj = bpy.context.active_object
    
    mesh = bpy.types.Mesh;
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        selected_vertex_arr = [ v for v in bm.select_history if isinstance(v, bmesh.types.BMVert) ]
    
        if len( selected_vertex_arr ) >= 2:
            
            vertex1 = selected_vertex_arr[-2];
            vertex2 = selected_vertex_arr[-1];
            
            res = ( vertex2.co - vertex1.co ).length;

            #
            bmesh.update_edit_mesh( active_obj.data );
         

    return res;

def make_edges_perpendicular_to_surface():
    
    
    res = False;
    

    active_obj = bpy.context.active_object
    
    mesh = bpy.types.Mesh;
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        selected_face_arr = [ f for f in bm.faces if f.select ];
        
        if len( selected_face_arr ) == 1:
        
            face = selected_face_arr[0];
                
            selected_face_0_vert_tuple =  vectorToTuple( face.verts[0].co );
            selected_face_0_normal_tuple = vectorToTuple( face.normal );
                
            selected_edge_arr = [
                    e for e in bm.edges
                    if e.select and not any( f in [ face ] for f in e.link_faces )
            ];
            
            
            #
            for value in selected_edge_arr:
                temp_vertex1 = value.verts[0];
                temp_vertex2 = value.verts[1];
                
                
                if not check_vertex_on_face( vectorToTuple( value.verts[0].co ), selected_face_0_vert_tuple, selected_face_0_normal_tuple ):
                    temp_vertex1 = value.verts[1];
                    temp_vertex2 = value.verts[0];
                

                #
                edge_direction = -1 if ( temp_vertex2.co - temp_vertex1.co ).angle( face.normal ) > math.pi / 2 else 1;
                new_vec = temp_vertex1.co +  edge_direction * face.normal * ( temp_vertex2.co - temp_vertex1.co ).length;
                
                
                temp_vertex2.co = new_vec;
                
        #
        bmesh.update_edit_mesh( active_obj.data );


        res = True; 
        
#make_edges_perpendicular_to_surface();    
        
        

def vertex_to_plane():
    res = False;
    

    active_obj = bpy.context.active_object
    
    mesh = bpy.types.Mesh;
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        

        selected_vertex_arr = [ v for v in reversed(bm.select_history) if isinstance(v, bmesh.types.BMVert) ]

        selected_vertex_arr.reverse();

        if len( selected_vertex_arr ) >= 4:
            
            vertex1 = selected_vertex_arr[0];
            vertex2 = selected_vertex_arr[1];
            vertex3 = selected_vertex_arr[2];
            vertex4 = selected_vertex_arr[3];
            
            l0_vertices_to_plane( [ vertex1, vertex2, vertex3 ], [ vertex4 ] )
            

            #
            bmesh.update_edit_mesh( active_obj.data );
            
            res = True;
            
            
    return res;

#vertex_to_plane();

def l0_make_frame(origin, x_point, plane_point):
    """
    origin      : A1 / B1
    x_point     : A0 / B0   
    plane_point : A2 / B2   
    """
    X = (x_point - origin).normalized()

    Z = X.cross(plane_point - origin).normalized()

    Y = Z.cross(X)

    return mathutils.Matrix((X, Y, Z)).transposed();

def l0_fit_planes_by_6_points( vector_arr, offset = 0 ):

    A0, A1, A2, B0, B1, B2 = vector_arr;
    

    # 坐标系（原点在 A1 / B1
    MA = l0_make_frame(A1, A0, A2)
    MB = l0_make_frame(B1, B0, B2)

    # rotate
    R = MA @ MB.transposed()

    # shift
    t = A0 - (R @ B0)
    
    # offset
    ZA = MA.col[2].to_3d()
    
    t = t + ZA * offset
    

    
    return R, t

def plane_to_plane( context ):
    active_obj = bpy.context.active_object


    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)

        selected_verctor_arr = [ v.co for v in reversed(bm.select_history) if isinstance(v, bmesh.types.BMVert) ]
        
        if len(selected_verctor_arr) >= 6:
        
            R, t = l0_fit_planes_by_6_points( 
            
                selected_verctor_arr[:6],
                context.scene.pcpg.vertices_offset
            )

            M = mathutils.Matrix.Translation(t) @ R.to_4x4()

            active_obj.matrix_world = M @ active_obj.matrix_world;


def surfaces_to_plane( base_index ):
    
    res = False;
    

    active_obj = bpy.context.active_object
    
    mesh = bpy.types.Mesh;
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        

        selected_face_arr = [ v for v in reversed(bm.select_history) if isinstance(v, bmesh.types.BMFace) ]
        
        
        if len( selected_face_arr ) >= 1:
            
            for value in selected_face_arr:
                
                temp_vertex_arr = value.verts;
                temp_vertex_arr_length = len( temp_vertex_arr );
                
                chosen_indices = { (base_index + i) % temp_vertex_arr_length for i in range(3) }
                
                chosen_vertex_arr = [];
                unchosen_vertex_arr = [];
                
                for i, v in enumerate(temp_vertex_arr):
                    
                    if i in chosen_indices:
                        chosen_vertex_arr.append(v)
                    else:
                        unchosen_vertex_arr.append(v)

                #
                l0_vertices_to_plane( chosen_vertex_arr, unchosen_vertex_arr );
                
                #
                value.select_set(False);
            
            
            #
            bm.select_history.clear();
            
            selected_face_arr[-1].select_set(True);
                
            #
            bmesh.update_edit_mesh( active_obj.data );
            
            res = True;
                      
    return res; 


def l0_vertices_to_plane( base_vertex_arr, need_moved_vertex_arr ):
    
    vertex1 = base_vertex_arr[0];
    vertex2 = base_vertex_arr[1];
    vertex3 = base_vertex_arr[2];
    
    plane_normal_vec = ( vertex1.co - vertex2.co ).cross( vertex3.co - vertex2.co ).normalized();
    
    for v in need_moved_vertex_arr:
                
        vertex4 = v;

        projection_to_plane_normal_length = ( vertex4.co - vertex3.co ).dot( plane_normal_vec );
        
        projected_vertex = vertex4.co - plane_normal_vec * projection_to_plane_normal_length;
        
        
        #
        vertex4.co = projected_vertex;
        
def view_align_to_selected_face(context):
    active_obj = bpy.context.active_object
    

    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
    
        selected_face_arr = [ f for f in bm.faces if f.select ];
        
        if len(selected_face_arr) >= 1:
        
            face = selected_face_arr[0];    
            
            #
            r3d = context.area.spaces.active.region_3d
           
            view_mat = r3d.view_matrix.copy()
            view_mat.invert()

            view_dir = r3d.view_rotation @ mathutils.Vector((0.0, 0.0, -1.0))    
                
            #
            if view_dir.dot(face.normal) > 0:
                
                bpy.ops.view3d.view_axis( type ='BOTTOM', align_active = True, relative= False );
                
            else:
                bpy.ops.view3d.view_axis( type ='TOP', align_active = True, relative= False );

 



# -----------------------------
is_construction_vert_layer = None;
is_construction_edge_layer = None;


def get_construction_layer():

    active_object = bpy.context.active_object
    bm = bmesh.from_edit_mesh( active_object.data )
    
    #
    is_construction_vert_layer = bm.verts.layers.int.get("is_constrcution_vert_int")

    if is_construction_vert_layer is None:
        is_construction_vert_layer = bm.verts.layers.int.new("is_constrcution_vert_int")
    
    #   
    is_construction_edge_layer = bm.edges.layers.int.get("is_constrcution_edge_int")

    if is_construction_edge_layer is None:
        is_construction_edge_layer = bm.edges.layers.int.new("is_constrcution_edge_int")    
        
    return is_construction_vert_layer, is_construction_edge_layer;


def get_construcion_vertex_arr( is_construction_vert_layer ):
    
    res_arr = [];
    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
    
        for v in bm.verts:
        
            if v[is_construction_vert_layer] == 1:
                
                res_arr.append( v );
            
    return res_arr;


def get_construcion_edge_arr( is_construction_edge_layer ):
    
    res_arr = [];
    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
    
        for v in bm.edges:
        
            if v[is_construction_edge_layer] == 1:
                
                res_arr.append( v );
            
    return res_arr;
        

def create_mass_center():
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
    
        verts_set = set();
    
        for v in bm.verts:
            if v.select:
                verts_set.add(v)
    
        for e in bm.edges:
            if e.select:
                verts_set.add(e.verts[0])
                verts_set.add(e.verts[1])
    
        for f in bm.faces:
            if f.select:
                for v in f.verts:
                    verts_set.add(v)
    
        #
        if not verts_set:
            raise RuntimeError("not select element")
    
        center_vec = mathutils.Vector( ( 0.0, 0.0, 0.0 ) )
        for v in verts_set:
            center_vec += v.co
    
        center_vec /= len(verts_set);
        
        vert = bm.verts.new( center_vec );
        
        #
        vert[ get_construction_layer()[0] ] = 1;
        
        #
        radius = ( center_vec - list( verts_set )[0].co ).length;
        
        #
        bmesh.update_edit_mesh(bpy.context.active_object.data)
        
        return ( center_vec, radius );

#res = l0_calculate_center_and_radius();
#print(  res );


def create_vertex( coordinage_vect ):
    active_obj = bpy.context.active_object

    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        vertex = bm.verts.new( coordinage_vect );
        
        #
        vertex[ get_construction_layer()[0] ] = 1;
        
        
        #
        bmesh.update_edit_mesh( active_obj.data );
        
    

def create_polyline( coordinate_vector_arr, close_loop = True ):

    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        #
        bm.select_history.clear();  
        
        #
        is_construction_edge_layer = get_construction_layer()[1];

        prev_vert = None
        first_vert = None
        
        count = 0;
        for co in coordinate_vector_arr:
            v = bm.verts.new(co)
            
            #
            if count < 3:
                v.select_set(True);
            count = count + 1;
            
            
            if prev_vert:
                
                temp_edge = bm.edges.new( ( prev_vert, v ) )
                
                #
                temp_edge[ is_construction_edge_layer ] = 1;
                
            else:
                first_vert = v
                
            prev_vert = v
            

        if close_loop and prev_vert and first_vert:
            temp_edge = bm.edges.new( ( prev_vert, first_vert ) );
            
            temp_edge[ is_construction_edge_layer ] = 1;
            
        #
        bm.select_history.clear();  
        
        #
        bmesh.update_edit_mesh( active_obj.data );
        
    



def l0_generate_circle_points(center, radius, num_points, normal=None):

    center = mathutils.Vector(center)

    if normal is None:
        normal = mathutils.Vector((0.0, 0.0, 1.0))
    else:
        normal = mathutils.Vector(normal).normalized()

    # 选择一个不与 normal 平行的向量
    if abs(normal.z) < 0.999:
        a = mathutils.Vector((0.0, 0.0, 1.0))
    else:
        a = mathutils.Vector((1.0, 0.0, 0.0))

    # 平面内正交基
    u = normal.cross(a).normalized()
    v = normal.cross(u)   # 已自动单位化

    points = []

    for i in range(num_points):
        angle = 2 * math.pi * i / num_points
        pt = center + radius * (
            math.cos(angle) * u +
            math.sin(angle) * v
        )
        points.append(tuple(pt))

    return points

    
def create_circle_from_radius( center_tuple, radius, point_num = 12, normal = None ):
    
    
    #
    circle_tuple_arr = l0_generate_circle_points( center_tuple, radius, point_num, normal );
    
    
    #
    create_vertex( center_tuple );
    
    #
    create_polyline( circle_tuple_arr );
    

def create_circle_from_selected_point( radius, point_num = 12  ):    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
                        
        selected_vertex_arr = [ v for v in bm.verts if v.select];
        
        if len( selected_vertex_arr ) >= 1:
            
            vertex = selected_vertex_arr[0];
            create_circle_from_radius( (vertex.co[0], vertex.co[1], vertex.co[2]), radius, point_num );
            
    
def create_circle_from_selected_points( point_num = 12  ):
    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
                        
        selected_vertex_arr = [ v for v in bm.verts if v.select];
        
        if len( selected_vertex_arr ) >= 3:
            
            vect_a = selected_vertex_arr[1].co - selected_vertex_arr[0].co;
            vect_b = selected_vertex_arr[2].co - selected_vertex_arr[0].co;
            
            
            cross_ab = vect_a.cross(vect_b );
            norm_cross_ab2 = cross_ab.dot( cross_ab );
            
            if norm_cross_ab2 == 0:
                raise ValueError("Three points on the same line. Chose different one.");
                
            
            #
            alpha = vect_a.dot( vect_a ) * vect_b.cross( cross_ab );
            beta  = vect_b.dot( vect_b ) * vect_a.cross( cross_ab )
            center_vec = selected_vertex_arr[0].co + ( alpha - beta ) / ( 2 * norm_cross_ab2 );
            
            #
            radius = ( center_vec - selected_vertex_arr[0].co ).length;
        

    
            #
            create_circle_from_radius( center_vec, radius, point_num, ( cross_ab[0], cross_ab[1], cross_ab[2] ) );
    


#create_circle_from_selected_points(30);
    
    



def to_construction_element():
    
    active_obj = bpy.context.active_object
        
    if active_obj.mode == "EDIT":
        
        bm = bmesh.from_edit_mesh(active_obj.data);
        
        #
        for v in bm.verts:
            if v.select:
                v[ get_construction_layer()[0] ] = 1;
                
        for v in bm.edges:
            if v.select:
                v[ get_construction_layer()[1] ] = 1;
        
                
        #
        bmesh.update_edit_mesh( active_obj.data );

def untrack_construction_element():
    
    active_obj = bpy.context.active_object
        
    if active_obj.mode == "EDIT":
        
        bm = bmesh.from_edit_mesh(active_obj.data);
        
        #
        for v in bm.verts:
            if v.select:
                v[ get_construction_layer()[0] ] = 0;
                
        for v in bm.edges:
            if v.select:
                v[ get_construction_layer()[1] ] = 0;
                
        #
        bmesh.update_edit_mesh( active_obj.data );
    


def untrack_construction_vertices( vertex_index_arr ):
    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        for v in bm.verts:
        
            if v[ get_construction_layer()[0] ] == 1 and v.index in vertex_index_arr:
                
                v[ get_construction_layer()[0] ] = 0;
        

 
def untrack_construction_edges( edge_index_arr ):
    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        for v in bm.edges:
        
            if v[ get_construction_layer()[1] ] == 1 and v.index in edge_index_arr:
                
                v[ get_construction_layer()[1] ] = 0;
        
          

def delete_construction_vertices( vertex_index_arr ):
    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        vertex_arr = [];
        
        for v in bm.verts:
        
            if v[ get_construction_layer()[0] ] == 1 and v.index in vertex_index_arr:
                
                vertex_arr.append(v);
        
                bmesh.ops.dissolve_verts( bm, verts=[ v ] );
         
        # 
        bmesh.update_edit_mesh(active_obj.data);
         
        #
        for v in vertex_arr:
            if v and v.is_valid:
                bmesh.ops.delete( bm, geom=[v] );
                
        # 
        bmesh.update_edit_mesh(active_obj.data); 

def delete_construction_edges( edge_index_arr ):
    
    active_obj = bpy.context.active_object
    
    if active_obj.mode == "EDIT":
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        edge_arr = [];
        
        for v in bm.edges:
        
            if v[ get_construction_layer()[1] ] == 1 and v.index in edge_index_arr:
                
                edge_arr.append(v);
        
                bmesh.ops.dissolve_edges( bm, edges=[ v ] );
                
         
        # 
        bmesh.update_edit_mesh(active_obj.data);
         
        #
        for v in edge_arr:
            if v and v.is_valid:
                bmesh.ops.delete( bm, geom = [ v ], context='EDGES' );
                
        # 
        bmesh.update_edit_mesh(active_obj.data);        
         
                 
    

#is_construction_vert_layer, is_construction_edge_layer = get_construction_layer(); 



# ------------------------ UI ------------------------

class PrinterCADPropertyGroup( bpy.types.PropertyGroup ):
    
    def update_vertex_angle(self, context):
        set_vertices_angle( self.vertices_angle );
    
    def update_vertices_length(self, context):
        vertices_length = self.vertices_length;
        
        #
        if bpy.context.scene.unit_settings.length_unit == 'MILLIMETERS':
            
            vertices_length = self.vertices_length / 1000 / self.length_unit_scale_factor;
            
        #if bpy.context.scene.unit_settings.length_unit == 'MILLIMETERS':
        #    
        #    length = self.edge_length / 1000;   
        
        set_vertices_length( vertices_length );
            
    def update_edge_length(self, context):
        edge_length = self.edge_length;
        
        #
        if bpy.context.scene.unit_settings.length_unit == 'MILLIMETERS':
            
            edge_length = self.edge_length / 1000 / self.length_unit_scale_factor;
        
        #
        set_edges_length( edge_length, self.edge_length_flip_bool, self.edge_length_both_end_bool );
    
    length_unit_scale_factor: bpy.props.FloatProperty(
        name="Length Unit Scale Factor", 
        default=1,
        min=0.0, 
        precision=360,
    )    
    
    display_num : bpy.props.IntProperty( name="Display Number", default=10, min=0, max=9999);
    
    division_point_num : bpy.props.IntProperty( name="Division Point Number: the number of division points", default=1, min=1, max=9999);
    
    vertices_angle: bpy.props.FloatProperty(
        name="Vertices Angle", 
        default=90,
        min=-360, 
        precision=360,
        update=update_vertex_angle
    )    

    vertices_length: bpy.props.FloatProperty(
        name="Edge Length", 
        default=1.0,
        min=0.0001, 
        precision=4,
        update=update_vertices_length
    )
    
    vertices_offset: bpy.props.FloatProperty(
        name="Offset", 
        default=0,
        min=-9999, 
        precision=4,
    )
    

    edge_length: bpy.props.FloatProperty(
        name="Edge Length", 
        default=1.0,
        min=0.0001, 
        precision=4,
        update=update_edge_length
    )
    
    edge_length_flip_bool: bpy.props.BoolProperty( name="Flip End", default=False, )
    edge_length_both_end_bool: bpy.props.BoolProperty( name="Both End", default=False, )
    
    
    face_base_index : bpy.props.IntProperty( name="Base Index: specifies the baseline for flattening and where flattening starts", default=0, min=0, max=9999);
    
    radius : bpy.props.FloatProperty(
        name="Radius", 
        default=1.0,
        min=0.0001, 
        precision=4,
    );
    
    point_num : bpy.props.IntProperty( name="Point Number", default=12, min=3, max=9999);

class ApplyAllTransform(bpy.types.Operator):
    
    bl_idname = "pc.apply_all_transform"
    bl_label = "Apply all transform"
    bl_description = "Apply all transform"

    
    def execute(self, context):
        bpy.ops.object.mode_set( mode= 'OBJECT' );
        bpy.ops.object.transform_apply( location= True, rotation= True, scale= True, );
        bpy.ops.object.mode_set( mode= 'EDIT' );

        return {'FINISHED'}  

class CreateEquidistantPoints(bpy.types.Operator):
    
    bl_idname = "pc.create_equidistant_points"
    bl_label = "Create equidistant points. Select 1 edge"
    bl_description = "Create equidistant points. Select 1 edge"

    
    def execute(self, context):
        create_equidistant_points( context.scene.pcpg.division_point_num );

        return {'FINISHED'}  
    
    
class MakeEdgesPerpendicularToSurface(bpy.types.Operator):
    
    bl_idname = "pc.make_edges_perpendicular_to_surface"
    bl_label = "Make edges perpendicular to surface. Select edges and 1 face"
    bl_description = "Make edges perpendicular to surface. Select 1 face and edges"

    
    def execute(self, context):
        make_edges_perpendicular_to_surface();

        return {'FINISHED'}    

class VertexToPlane(bpy.types.Operator):
    
    bl_idname = "pc.vertex_to_plane"
    bl_label = "Vertex to plane"
    bl_description = "Make last vertex to plane. Select 4 vertices individually"

    
    def execute(self, context):
        vertex_to_plane();

        return {'FINISHED'}    

class PlaneToPlane(bpy.types.Operator):
    
    bl_idname = "pc.plane_to_plane"
    bl_label = "Plane to plane"
    bl_description = "Fit plane to plane. Select 6 vertices individually( 3 vertices for each plane ). Try different angles! Apply transformation first!"

    def execute(self, context):
        plane_to_plane( context );

        return {'FINISHED'}  

class SurfacesToPlane(bpy.types.Operator):
    
    bl_idname = "pc.surfaces_to_plane"
    bl_label = "Surfaces to plane"
    bl_description = "Flatten Surfaces. Select faces."
    
    def execute(self, context):
        surfaces_to_plane( context.scene.pcpg.face_base_index );

        return {'FINISHED'}   
        
    
class ViewAlignToSelectedFace(bpy.types.Operator):
    
    bl_idname = "pc.view_align_to_selected_face"
    bl_label = "View align to selected face"
    bl_description = "Make view align to selected face. Select 1 face"

    
    def execute(self, context):
        view_align_to_selected_face( context );

        return {'FINISHED'}   
    

class CreateMassCenter(bpy.types.Operator):
    
    bl_idname = "pc.create_mass_center"
    bl_label = "Create mass center"
    bl_description = "Create mass center. Select vertices, edges, faces"

    
    def execute(self, context):
        center_vec, radius = create_mass_center( );
        
        

        return {'FINISHED'}   

class CreateCircleFromSelectedPoint(bpy.types.Operator):
    
    bl_idname = "pc.create_circle_from_selected_point"
    bl_label = "Create circle from selected point"
    bl_description = "Create circle from selected point. Select 1 vertice."

    
    def execute(self, context):
        
        radius = context.scene.pcpg.radius;
        if bpy.context.scene.unit_settings.length_unit == 'MILLIMETERS':
            
            radius = context.scene.pcpg.radius / 1000 / context.scene.pcpg.length_unit_scale_factor;
        
        create_circle_from_selected_point( radius, context.scene.pcpg.point_num );

        return {'FINISHED'}  

class CreateCircleFromSelectedPoints(bpy.types.Operator):
    
    bl_idname = "pc.create_circle_from_selected_points"
    bl_label = "Create circle from selected points"
    bl_description = "Create circle from selected points. Select at least 3 vertice."

    
    def execute(self, context):
        
        create_circle_from_selected_points( context.scene.pcpg.point_num );

        return {'FINISHED'}  

class ToConstructionElement(bpy.types.Operator):
    
    bl_idname = "pc.to_construction_element"
    bl_label = "Change verts and edges to construction element"
    bl_description = "Change verts and edges to construction element"

    def execute(self, context):
        
        to_construction_element();
        
        return {'FINISHED'}   

class UntrackConstructionElement(bpy.types.Operator):
    
    bl_idname = "pc.untrack_construction_element"
    bl_label = "Untrack construction element"
    bl_description = "Untrack construction element"

    def execute(self, context):
        
        untrack_construction_element();
        
        return {'FINISHED'}   
    

class UntrackConstructionVertex(bpy.types.Operator):
    
    bl_idname = "pc.untrack_construction_vertex"
    bl_label = "Utrack construction vertex"
    bl_description = "Utrack construction vertex"

    vert_index: bpy.props.IntProperty();

    def execute(self, context):
            
        #
        untrack_construction_vertices( [ self.vert_index ] );

        return {'FINISHED'}   

class UntrackConstructionEdge(bpy.types.Operator):
    
    bl_idname = "pc.untrack_construction_edge"
    bl_label = "Utrack construction edge"
    bl_description = "Utrack construction edge"

    edge_index: bpy.props.IntProperty();

    def execute(self, context):
            
        #
        untrack_construction_edges( [ self.edge_index ] );

        return {'FINISHED'}    

class UntrackAllConstruction(bpy.types.Operator):
    
    bl_idname = "pc.untrack_all_construction"
    bl_label = "Utrack all construction"
    bl_description = "Utrack all construction"


    def execute(self, context):    
        
        active_obj = bpy.context.active_object
        
        if active_obj.mode == "EDIT":
            bm = bmesh.from_edit_mesh(active_obj.data)
            
            #        
            construcion_vertex_arr = get_construcion_vertex_arr( get_construction_layer()[0] );
            construcion_edge_arr = get_construcion_edge_arr( get_construction_layer()[1] );
            
            #
            untrack_construction_vertices( [ v.index for v in construcion_vertex_arr ] );
                
            #
            untrack_construction_edges( [ v.index for v in construcion_edge_arr ] );
    
            return {'FINISHED'}           

class DeleteConstructionVertex(bpy.types.Operator):
    
    bl_idname = "pc.delete_construction_vertex"
    bl_label = "Delete construction vertex"
    bl_description = "Delete construction vertex"

    vert_index: bpy.props.IntProperty();

    def execute(self, context):
        
        try:
            #
            delete_construction_vertices( [ self.vert_index ] );
        except:
            print("DeleteConstructionVertex error.");

        return {'FINISHED'}   

class DeleteConstructionEdge(bpy.types.Operator):
    
    bl_idname = "pc.delete_construction_edge"
    bl_label = "Delete construction edge"
    bl_description = "Delete construction edge"

    edge_index: bpy.props.IntProperty();

    def execute(self, context):
            
        #
        try:
            #
            delete_construction_edges( [ self.edge_index ] );
        except:
            print("DeleteConstructionEdge error.");
        

        return {'FINISHED'}   

class DeleteAllConstruction(bpy.types.Operator):
    
    bl_idname = "pc.delete_all_construction"
    bl_label = "Delete all construction"
    bl_description = "Delete all construction"


    def execute(self, context):    
        
        active_obj = bpy.context.active_object
        
        if active_obj.mode == "EDIT":
            bm = bmesh.from_edit_mesh(active_obj.data)
            
            #      
            construcion_vertex_arr = get_construcion_vertex_arr( get_construction_layer()[0] );
            construcion_edge_arr = get_construcion_edge_arr( get_construction_layer()[1] );
            
            #
            try:
                #
                delete_construction_vertices( [ v.index for v in construcion_vertex_arr ] );
            except:
                print("DeleteAllConstruction error.");
                
            #
            try:
                delete_construction_edges( [ v.index for v in construcion_edge_arr ] );
            except:
                print("DeleteAllConstruction error.");
    
            return {'FINISHED'}  


# 创建一个新的面板
class MainPanel(bpy.types.Panel):
    bl_label = "PrinterCAD"  # 面板的名称
    bl_idname = "VIEW3D_PT_PrinterCADPanel"  # 面板的唯一标识符
    bl_space_type = 'VIEW_3D'  # 该面板显示的位置，VIEW_3D 表示 3D 视图
    bl_region_type = 'UI'  # 在 UI 区域中显示
    bl_category = 'PrinterCAD'  # 侧边栏的标签，点击侧边栏时会显示的选项卡

    def draw(self, context):
        layout = self.layout
        
        scene = context.scene
        
        active_obj = bpy.context.active_object

        if not active_obj or active_obj.mode != "EDIT":
            layout.label( text="PrinterCAD only works in Edit Mode" );
            return;
        
        bm = bmesh.from_edit_mesh(active_obj.data)
        
        #
        if active_obj.location != mathutils.Vector( ( 0, 0, 0 ) ) \
                or mathutils.Vector( active_obj.rotation_euler[:] ) != mathutils.Vector( ( 0, 0, 0 ) ) \
                or active_obj.scale != mathutils.Vector( ( 1, 1, 1 ) ): 
            
            box = layout.box();
            box.label(text="Apply transforms first to avoid calculation errors！", icon="COLORSET_01_VEC");
            
            box.operator("pc.apply_all_transform", icon="MOD_PARTICLE_INSTANCE", text=f"Apply all transforms")
            
        # Length Unit Scale Factor
        box = layout.box()
        split = box.split( factor=0.4 )
        split.column().label( text="Length Unit Scale Factor", icon= "STRIP_COLOR_04" );
        split.column().prop( context.scene.pcpg, "length_unit_scale_factor", text="" );
        
        # Selected Element
        box = layout.box()
        split = box.split( factor=0.4 )
        split.column().label( text="Selected Element", icon= "STRIP_COLOR_04" );
        split.column().prop( context.scene.pcpg, "display_num", text="" );

        
        row = box.row();
        split = box.split( factor=0.3 )
        split.column().label(text="Index");
        
        split = split.split( factor=0.4 )
        split.column().label(text="Type");
        split.column().label(text="Construction Status");
        
        
            
        current_display_num = 0;
        
        if context.tool_settings.mesh_select_mode[0]:  
            is_construction_vert_layer, is_construction_edge_layer = get_construction_layer();
            
            for v in bm.verts :
                if v.select:
                    
                    if current_display_num >= context.scene.pcpg.display_num:
                        break;
                    current_display_num = current_display_num + 1;
                    
                    row = box.row();
                    row.label( text=f"{v.index}" );
                    row.label( text=f"Vert" );
                    row.label( text=f"{'yes' if v[is_construction_vert_layer] == 1 else 'no'}" );
            
        elif context.tool_settings.mesh_select_mode[1]:  
            is_construction_vert_layer, is_construction_edge_layer = get_construction_layer();
            
            for v in bm.edges :
                if v.select:
                    
                    if current_display_num >= context.scene.pcpg.display_num:
                        break;
                    current_display_num = current_display_num + 1;
                    
                    row = box.row();
                    row.label( text=f"{v.index}" );
                    row.label( text=f"Edge" );
                    row.label( text=f"{'yes' if v[is_construction_edge_layer] == 1 else 'no'}" );
            
        elif context.tool_settings.mesh_select_mode[2]:  
            for v in bm.faces :
                if v.select:
                    
                    if current_display_num >= context.scene.pcpg.display_num:
                        break;
                    current_display_num = current_display_num + 1;
                    
                    row = box.row();
                    row.label( text=f"{v.index}" );
                    row.label( text=f"Face" );
                    row.label( text=f"-" );
        
        
        # Vertices
        box = layout.box();
        box.label(text="Vertices", icon= "STRIP_COLOR_04");
        
        if context.tool_settings.mesh_select_mode[0]:  
            
            
            row = box.row();
            split = row.split( factor=0.5 )
            split.column().label(text="2 Vertices' length:", icon="DRIVER_DISTANCE");
            
            res = get_vertices_length();
            res = res * 1000 * context.scene.pcpg.length_unit_scale_factor if bpy.context.scene.unit_settings.length_unit == "MILLIMETERS" else res;
            res = f"{round(res,2)}" if res is not False else "-";
            split.column().label(text=f"{res}");
            split.column().prop( context.scene.pcpg, "vertices_length", text="" );
            
            
            row = box.row();
            split = row.split( factor=0.5 )
            split.column().label(text="3 Vertices' Angle:", icon="DRIVER_ROTATIONAL_DIFFERENCE");
            
            res = get_vertices_angle();
            res = f"{round(res,2)}°" if res is not False else "-";
            split.column().label(text=f"{res}");        
            split.column().prop( context.scene.pcpg, "vertices_angle", text="" );
            
            #
            row = box.row();
            row.operator("pc.vertex_to_plane", icon="LIGHT_AREA", text=f"Vertex to Plane")
            
            #
            row = box.row();
            split = row.split( factor=0.3 )
            split.column().prop( context.scene.pcpg, "vertices_offset", text="" );
            split.column().operator("pc.plane_to_plane", icon="SELECT_EXTEND", text=f"Plane to Plane")
            
        # Edges
        box = layout.box()
        split = box.split( factor=0.4 )
        split.column().label( text="Edges", icon= "STRIP_COLOR_04" );
        split.column().prop( context.scene.pcpg, "display_num", text="" );
        

        if context.tool_settings.mesh_select_mode[1]: 
            row = box.row();
            row.label(text="Index");
            row.label(text="Length");

            
            selected_edge_with_length_arr = get_edges_length();
            
            current_display_num = 0;
            
            for temp_edge, temp_length in selected_edge_with_length_arr:
                
                if current_display_num >= context.scene.pcpg.display_num:
                    break;
                current_display_num = current_display_num + 1;
                
                row = box.row();
                row.label( text=f"{temp_edge.index}" );
                
                res = temp_length * 1000 * context.scene.pcpg.length_unit_scale_factor if bpy.context.scene.unit_settings.length_unit == "MILLIMETERS" else temp_length;
                row.label( text=f"{round( res, 4 )}" );
                
            #
            row = box.row();
            split = row.split( factor=0.5 )
            split.column().label(text="2 Edges' Angle:", icon="DRIVER_ROTATIONAL_DIFFERENCE");
            
            res = get_edges_angle();
            res = f"{round(res,2)}°" if res is not False else "-";
            
            split.column().label(text=f"{res}");
               
            #
            row = box.row();
            split = row.split( factor=0.25 )
            split.column().prop( context.scene.pcpg, "edge_length_flip_bool", text="Flip End", );
            split = split.split( factor=0.33 )
            split.column().prop( context.scene.pcpg, "edge_length_both_end_bool", text="Both Ends", );
            split.column().prop( context.scene.pcpg, "edge_length", text="Set Length", icon="DRIVER_DISTANCE" );
            
            #
            row = box.row();
            split = row.split( factor=0.3 )
            split.column().prop( context.scene.pcpg, "division_point_num", text="" );
            split.column().operator("pc.create_equidistant_points", icon="CENTER_ONLY", text=f"Create Equidistant Points")
            

            
            #
            row = box.row();
            row.operator("pc.make_edges_perpendicular_to_surface", icon="AXIS_FRONT", text=f"Make Edges Perpendicular to Surface")
        
        # Faces
        box = layout.box();
        box.label(text="Faces", icon= "STRIP_COLOR_04");
        
        if context.tool_settings.mesh_select_mode[2]: 
            row = box.row();
            split = row.split( factor=0.3 )
            split.column().prop( context.scene.pcpg, "face_base_index", text="" );
            split.column().operator("pc.surfaces_to_plane", icon="OUTLINER_DATA_SURFACE", text=f"Flatten Surfaces");
            
            #
            row = box.row();
            row.operator("pc.view_align_to_selected_face", icon="SNAP_FACE_CENTER", text=f"View Align to Face");
        
        # Construction
        box = layout.box();
        box.label(text="Construction", icon= "STRIP_COLOR_04");
        
        #
        row = box.row();  
        split = row.split( factor=0.5 )   
        split.column().operator("pc.to_construction_element", icon="LINKED", text=f"Track Selection");
        split.column().operator("pc.untrack_construction_element", icon="TRASH", text=f"Untrack Selection");
        
        row = box.row();
        row.operator("pc.create_mass_center", icon="LIGHTPROBE_SPHERE", text=f"Create Mass Center");
        
        row = box.row();
        split = row.split( factor=0.2 )
        split.column().prop( context.scene.pcpg, "radius", text="" );
        
        split = split.split( factor=0.25 )
        split.column().prop( context.scene.pcpg, "point_num", text="" );
        split.column().operator("pc.create_circle_from_selected_point", icon="PROP_OFF", text=f"Create Circle From Center Point");
        
        #
        row = box.row();
        
        split = row.split( factor=0.2 )
        split.column().prop( context.scene.pcpg, "point_num", text="" );
        split.column().operator("pc.create_circle_from_selected_points", icon="PARTICLE_POINT", text=f"Create Circle From Arc Points");
        
        
        #
        row = box.row();
        row.label(text=" ");
        
        row = box.row();
        split = row.split( factor=0.4 );
        split.column().label(text="Construction Elements");
        split = split.split( factor=0.5 );
        split.column().operator("pc.untrack_all_construction", icon="UNLINKED", text=f"Untrack All");
        split.column().operator("pc.delete_all_construction", icon="TRASH", text=f"Delete All");
        
        row = box.row();
        split = row.split( factor=0.23 );
        split.column().label(text="Index");
        
        split = split.split( factor=0.25 )
        split.column().label(text="Type");
        split.column().label(text="Action");
        
        #
        for v in get_construcion_vertex_arr( get_construction_layer()[0] ):
            row = box.row();
            
            split = row.split( factor=0.3 );
            split.column().label(text=f"{v.index}");
            split = row.split( factor=0.2 )
            split.column().label(text=f"Vert");
            
            split = split.split( factor=0.5 )
            op = split.column().operator("pc.untrack_construction_vertex", icon="UNLINKED", text=f"Untrack");
            op.vert_index = v.index;
            op = split.column().operator("pc.delete_construction_vertex", icon="TRASH", text=f"Delete");
            op.vert_index = v.index;
            
            
        
        for v in get_construcion_edge_arr( get_construction_layer()[1] ):
            row = box.row();
            
            split = row.split( factor=0.3 );
            split.column().label(text=f"{v.index}");
            split = row.split( factor=0.2 );
            split.column().label(text=f"Edge");
            
            split = split.split( factor=0.5 )
            op = split.column().operator("pc.untrack_construction_edge", icon="UNLINKED", text=f"Untrack");
            op.edge_index = v.index;
            op = split.column().operator("pc.delete_construction_edge", icon="TRASH", text=f"Delete");
            op.edge_index = v.index;
            
                
                

            
        # Tips
        box = layout.box();
        box.label(text="Tips", icon= "STRIP_COLOR_04");
        
        box.row().label(text="- Apply transforms first to avoid calculation errors！");
        
        box.row().label(text="- Available units are currently limited to meters and millimeters.");
        
        box.row().label(text="- Some features require selecting elements individually");
        box.row().label(text="during use, that is, by clicking.");
            
            
            
bl_info = {
    "name": "PrinterCAD",
    "author": "BourneSuper",
    "version": (0, 9, 0),
    "location": "View3D > Sidebar > PrinterCAD Menu",
    "blender": (2, 80, 0),
    "category": "Mesh",
}


def register():
    bpy.utils.register_class(MainPanel);
    bpy.utils.register_class(PrinterCADPropertyGroup);
    bpy.utils.register_class(ApplyAllTransform);
    bpy.utils.register_class(CreateEquidistantPoints);
    bpy.utils.register_class(MakeEdgesPerpendicularToSurface);
    bpy.utils.register_class(VertexToPlane);
    bpy.utils.register_class(PlaneToPlane);
    bpy.utils.register_class(ViewAlignToSelectedFace);
    bpy.utils.register_class(SurfacesToPlane);
    bpy.utils.register_class(CreateMassCenter);
    bpy.utils.register_class(CreateCircleFromSelectedPoint);
    bpy.utils.register_class(CreateCircleFromSelectedPoints);
    bpy.utils.register_class(ToConstructionElement);
    bpy.utils.register_class(UntrackConstructionElement);
    bpy.utils.register_class(UntrackConstructionVertex);
    bpy.utils.register_class(UntrackConstructionEdge);
    bpy.utils.register_class(DeleteConstructionVertex);
    bpy.utils.register_class(DeleteConstructionEdge);
    bpy.utils.register_class(UntrackAllConstruction);
    bpy.utils.register_class(DeleteAllConstruction);
    
    
    bpy.types.Scene.pcpg = bpy.props.PointerProperty(type=PrinterCADPropertyGroup);
    
    
def unregister():
    
    bpy.utils.unregister_class(MainPanel);
    bpy.utils.unregister_class(PrinterCADPropertyGroup);
    bpy.utils.unregister_class(ApplyAllTransform);
    bpy.utils.unregister_class(CreateEquidistantPoints);
    bpy.utils.unregister_class(MakeEdgesPerpendicularToSurface);
    bpy.utils.unregister_class(VertexToPlane);
    bpy.utils.unregister_class(PlaneToPlane);
    bpy.utils.unregister_class(ViewAlignToSelectedFace);
    bpy.utils.unregister_class(SurfacesToPlane);
    bpy.utils.unregister_class(CreateMassCenter);
    bpy.utils.unregister_class(CreateCircleFromSelectedPoint);
    bpy.utils.unregister_class(CreateCircleFromSelectedPoints);
    bpy.utils.unregister_class(ToConstructionElement);
    bpy.utils.unregister_class(UntrackConstructionElement);
    bpy.utils.unregister_class(UntrackConstructionVertex);
    bpy.utils.unregister_class(UntrackConstructionEdge);
    bpy.utils.unregister_class(DeleteConstructionVertex);
    bpy.utils.unregister_class(DeleteConstructionEdge);
    bpy.utils.unregister_class(UntrackAllConstruction);
    bpy.utils.unregister_class(DeleteAllConstruction);
    
    
    del bpy.types.Scene.pcpg;

if __name__ == "__main__":
    register()
    #unregister();


    
print("PrinterCAD end");