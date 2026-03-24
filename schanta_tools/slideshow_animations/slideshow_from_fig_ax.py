
import numpy as np
import matplotlib.pyplot as plt

def fig_to_frame(fig):
    '''Converts a Matplotlib figure to a BGR NumPy array for OpenCV.'''
    fig.canvas.draw()
    buffer = fig.canvas.buffer_rgba()
    frame = np.frombuffer(buffer, dtype=np.uint8)
    height, width = fig.canvas.get_width_height()[::-1]
    frame = frame.reshape((height, width, 4))  
    frame = frame[:, :, :3]
    import cv2
    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    return frame

def set_up_writer(figsize, dpi, movie_name, frame_rate):
    '''Creates a VideoWriter using frame size from figsize and dpi.'''
    
    # Width and height from input dpi/figsize
    width = int(figsize[0] * dpi)
    height = int(figsize[1] * dpi)
    import cv2
    # Four character code
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') 
    
    # Video Writer call
    video_writer = cv2.VideoWriter(movie_name, fourcc, frame_rate, (width, height))
    
    return video_writer

def use_video_writer(video_writer, fig):
    '''Writes a frame to the video file and closes the figure.'''
    frame = fig_to_frame(fig)
    video_writer.write(frame)
    plt.close(fig)  
    
    
def generate_dummy_frame(ax, k):
    '''Updates an existing figure instead of creating a new one.'''
    
    # Clear the axes
    ax.clear()
    
    
    
    X = np.linspace(0,4,100)
    Y = np.sin(k*X)
    
    ax.plot(X, Y)
    ax.set_title(f'Frame {k}')
    ax.axhspan(0, 1, color='blue', alpha=0.25)
    
    return