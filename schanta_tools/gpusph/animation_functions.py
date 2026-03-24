import os, time
import numpy as np
import pyvista as pv
import matplotlib
#matplotlib.use("Agg")
import matplotlib.pyplot as plt





def make_PC_animation_frames(
                            title_string = 'GPUSPH Animation',
                            folder_name = 'sph_frames',
                            xmin = 0, xmax = 1000,
                            zmin = 0, zmax = 8,
                            path_to_vtp = None,
                            ti_0= 1, ti_f = 10,
                            t_start = 0, dt = 5,
                            SWL = None,
                            markersize = 1
                                ):
    ## Make folder for figure frames
    os.makedirs(f"./{folder_name}", exist_ok=True)
    
    ## Build up the figure
    fig, ax = plt.subplots(figsize=(11,4), dpi=200)
    # Labels
    ax.set_xlabel("x [m]", fontsize=20)
    ax.set_ylabel("z [m] (rel. to SWL.)", fontsize=14)
    ax.set_title(title_string, fontsize=14)
    # Initialize the scatter plot and text
    scat = ax.scatter([], [], s=markersize, c='dodgerblue', alpha=0.9, rasterized=True)
    time_text = ax.text(0.02, 0.98, "", transform=ax.transAxes,
                        ha="left", va="top", fontsize=14)
    # Set limits in x and z
    ax.set_xlim(xmin,xmax)
    ax.set_ylim(zmin, zmax)
    
    
    
    ## Read in the bathymetric point cloud from the first bathymetry
    file_T = f"{path_to_vtp}/PART_00001.vtp"
    mesh = pv.read(file_T)
    pts = mesh.points
    x,y,z = pts[:,0], pts[:,1],pts[:,2]
    
    ## Filter just for boundary particles in the middle
    part_id = mesh.point_data["Part type"]
    mask = (part_id == 1) & (y >= 0.25) & (y <= 0.45)
    
    ## Plot on the figure
    x_bound = x[mask]
    z_bound = z[mask] 
    ax.scatter(x_bound,z_bound, s=1, c='black', alpha=0.7)
    
    ## Plot SWL if relevant
    if SWL:
        ax.axhline(SWL,ls='--',color='grey')
    
    for j, t_ind in enumerate(range(ti_0, ti_f)):
        print(f"Working on {t_ind}")
        
        ## Read in the point cloud for this time step
        file_T = f"{path_to_vtp}/PART_{t_ind:05d}.vtp"
        file_n = os.path.basename(file_T)
        mesh = pv.read(file_T)
        pts = mesh.points
        x,y,z = pts[:,0], pts[:,1],pts[:,2]
        
        ## Filter just for fluid particles in the middle of the domain
        part_id = mesh.point_data["Part type"]
        mask = (part_id == 0) & (y >= 0.25) & (y <= 0.45)
        sx = x[mask]
        sz = z[mask] 
    
        ## Reset the offsets
        scat.set_offsets(np.c_[sx, sz])
        time_text.set_text(f"t = {t_start + j*dt:.1f} s\n{file_n}")
    
        fig.savefig(f"./{folder_name}/frame_{t_ind:05d}.png", bbox_inches="tight", pad_inches=0.1)
    
    plt.close(fig)
    
    return 
    
