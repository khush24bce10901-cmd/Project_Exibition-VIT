import tensorflow as tf

from dataset_tf import IMG_WIDTH, IMG_HEIGHT

OUTPUT_CHANNELS = 3

def downsample(filters, size, apply_batchnorm=True):
    """
    Creates a downsampling block (Encoder block).
    Conv -> Batch Norm -> Leaky ReLU
    """
    initializer = tf.random_normal_initializer(0., 0.02)
    result = tf.keras.Sequential()
    result.add(
        tf.keras.layers.Conv2D(filters, size, strides=2, padding='same',
                             kernel_initializer=initializer, use_bias=False))
    if apply_batchnorm:
        result.add(tf.keras.layers.BatchNormalization())
    result.add(tf.keras.layers.LeakyReLU())
    return result

def upsample(filters, size, apply_dropout=False):
    """
    Creates an upsampling block (Decoder block).
    Transposed Conv -> Batch Norm -> Dropout -> ReLU
    """
    initializer = tf.random_normal_initializer(0., 0.02)
    result = tf.keras.Sequential()
    result.add(
        tf.keras.layers.Conv2DTranspose(filters, size, strides=2,
                                        padding='same',
                                        kernel_initializer=initializer,
                                        use_bias=False))
    result.add(tf.keras.layers.BatchNormalization())
    if apply_dropout:
        result.add(tf.keras.layers.Dropout(0.5))
    result.add(tf.keras.layers.ReLU())
    return result

def build_generator():
    """
    Builds the U-Net Generator model.
    """
    inputs = tf.keras.layers.Input(shape=[IMG_HEIGHT, IMG_WIDTH, 3])

    down_stack = [
        downsample(64, 4, apply_batchnorm=False),  
        downsample(128, 4),                      
        downsample(256, 4),                     
        downsample(512, 4),                      
        downsample(512, 4),                      
        downsample(512, 4),                      
    ]

    up_stack = [
        upsample(512, 4, apply_dropout=True),     
        upsample(512, 4, apply_dropout=True),     
        upsample(256, 4),                         
        upsample(128, 4),                         
        upsample(64, 4),                          
    ]

    initializer = tf.random_normal_initializer(0., 0.02)
    last = tf.keras.layers.Conv2DTranspose(OUTPUT_CHANNELS, 4,
                                           strides=2,
                                           padding='same',
                                           kernel_initializer=initializer,
                                           activation='tanh')  

    x = inputs
    skips = []
    for down in down_stack:
        x = down(x)
        skips.append(x)

    skips = reversed(skips[:-1])

    for up, skip in zip(up_stack, skips):
        x = up(x)
        x = tf.keras.layers.Concatenate()([x, skip])

    x = last(x)

    return tf.keras.Model(inputs=inputs, outputs=x)

def build_discriminator():
    """
    Builds the PatchGAN Discriminator model.
    """
    initializer = tf.random_normal_initializer(0., 0.02)

    inp = tf.keras.layers.Input(shape=[IMG_HEIGHT, IMG_WIDTH, 3], name='input_image')
    tar = tf.keras.layers.Input(shape=[IMG_HEIGHT, IMG_WIDTH, 3], name='target_image')

    x = tf.keras.layers.concatenate([inp, tar])  

    down1 = downsample(64, 4, False)(x)      
    down2 = downsample(128, 4)(down1)        
    down3 = downsample(256, 4)(down2)        

    zero_pad1 = tf.keras.layers.ZeroPadding2D()(down3) 
    conv = tf.keras.layers.Conv2D(512, 4, strides=1,
                                  kernel_initializer=initializer,
                                  use_bias=False)(zero_pad1) 

    batchnorm1 = tf.keras.layers.BatchNormalization()(conv)
    leaky_relu = tf.keras.layers.LeakyReLU()(batchnorm1)
    zero_pad2 = tf.keras.layers.ZeroPadding2D()(leaky_relu)

    last = tf.keras.layers.Conv2D(1, 4, strides=1,
                                  kernel_initializer=initializer)(zero_pad2) 

    return tf.keras.Model(inputs=[inp, tar], outputs=last)

if __name__ == '__main__':
    print("--- Building and Verifying Models ---")
    
    generator = build_generator()
    print("\n--- Generator Summary ---")
    generator.summary()
    
    discriminator = build_discriminator()
    print("\n--- Discriminator Summary ---")
    discriminator.summary()

    sample_input = tf.random.uniform([1, IMG_HEIGHT, IMG_WIDTH, 3])
    gen_output = generator(sample_input, training=False)
    print(f"\nGenerator output shape for a sample input: {gen_output.shape}")
    print("\nVerification complete. If you see the model summaries, the script is working.")