
import os
import glob


#%%
def frames_to_movie(frame_dir,
                    ani_name='animation.mp4',
                    fps=1):

    '''
    Make an animation from all the frames in a folder, using the specified
    frames per second fps. Note that frame_dir must end in a / character.
    '''
    frame_paths = sorted(glob.glob(f'{frame_dir}*.png'))
    
    import cv2
    # Read the first image to get dimensions
    first_frame = cv2.imread( frame_paths[0])
    height, width, layers = first_frame.shape
    
    # Define the video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')  
    video = cv2.VideoWriter(ani_name, fourcc, fps, (width, height))
    
    # Write frames
    for frame_path in frame_paths:
        print(f'Working on : {frame_path}')
        frame = cv2.imread(frame_path)
        video.write(frame)
    
    video.release()
    print(f"Saved animation as {ani_name}")