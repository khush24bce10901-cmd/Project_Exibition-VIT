import tensorflow as tf
import os
import time
from datetime import datetime
import numpy as np
from PIL import Image

from model import build_generator, build_discriminator
from dataset_tf import create_dataset, IMG_WIDTH, IMG_HEIGHT

EPOCHS = 150
LAMBDA = 100 
CHECKPOINT_DIR = './outputs/checkpoints'
SAMPLES_DIR = './outputs/samples'

os.makedirs(CHECKPOINT_DIR, exist_ok=True)
os.makedirs(SAMPLES_DIR, exist_ok=True)

loss_object = tf.keras.losses.BinaryCrossentropy(from_logits=True)

def discriminator_loss(disc_real_output, disc_generated_output):
    real_loss = loss_object(tf.ones_like(disc_real_output), disc_real_output)
    generated_loss = loss_object(tf.zeros_like(disc_generated_output), disc_generated_output)
    total_disc_loss = real_loss + generated_loss
    return total_disc_loss

def generator_loss(disc_generated_output, gen_output, target):
    gan_loss = loss_object(tf.ones_like(disc_generated_output), disc_generated_output)
    l1_loss = tf.reduce_mean(tf.abs(target - gen_output))
    total_gen_loss = gan_loss + (LAMBDA * l1_loss)
    return total_gen_loss, gan_loss, l1_loss

def generate_and_save_images(model, epoch, test_input):
    prediction = model(test_input, training=False)
 
    predicted_image_array = (prediction[0] * 0.5 + 0.5) * 255
    predicted_image_array = predicted_image_array.numpy().astype(np.uint8)
 
    predicted_image = Image.fromarray(predicted_image_array)
    
    filename = f'image_at_epoch_{epoch:04d}.png'
    predicted_image.save(os.path.join(SAMPLES_DIR, filename))

generator_optimizer = tf.keras.optimizers.Adam(2e-5, beta_1=0.5)
discriminator_optimizer = tf.keras.optimizers.Adam(2e-5, beta_1=0.5)

generator = build_generator()
discriminator = build_discriminator()

checkpoint_prefix = os.path.join(CHECKPOINT_DIR, "ckpt")
checkpoint = tf.train.Checkpoint(generator_optimizer=generator_optimizer,
                                 discriminator_optimizer=discriminator_optimizer,
                                 generator=generator,
                                 discriminator=discriminator)
manager = tf.train.CheckpointManager(checkpoint, CHECKPOINT_DIR, max_to_keep=3)

@tf.function
def train_step(input_image, target, epoch):
    with tf.GradientTape() as gen_tape, tf.GradientTape() as disc_tape:
        gen_output = generator(input_image, training=True)
        disc_real_output = discriminator([input_image, target], training=True)
        disc_generated_output = discriminator([input_image, gen_output], training=True)
        gen_total_loss, gen_gan_loss, gen_l1_loss = generator_loss(disc_generated_output, gen_output, target)
        disc_loss = discriminator_loss(disc_real_output, disc_generated_output)

    generator_gradients = gen_tape.gradient(gen_total_loss, generator.trainable_variables)
    discriminator_gradients = disc_tape.gradient(disc_loss, discriminator.trainable_variables)
    generator_optimizer.apply_gradients(zip(generator_gradients, generator.trainable_variables))
    discriminator_optimizer.apply_gradients(zip(discriminator_gradients, discriminator.trainable_variables))
    return disc_loss, gen_total_loss

def fit(train_ds, epochs):
    start_time = time.time()
    
    test_input_batch, _ = next(iter(train_ds.take(1)))
    
    if manager.latest_checkpoint:
        print(f"Restored from {manager.latest_checkpoint}")
        checkpoint.restore(manager.latest_checkpoint)
    else:
        print("Initializing from scratch.")
    
    for epoch in range(epochs):
        epoch_start_time = time.time()
        d_loss_total, g_loss_total, step = 0, 0, 0

        for n, (input_image, target) in train_ds.enumerate():
            disc_loss, gen_loss = train_step(input_image, target, epoch)
            d_loss_total += disc_loss
            g_loss_total += gen_loss
            step += 1
            if (n+1) % 200 == 0:
                print(f"Epoch {epoch+1}, Step {n+1}, Gen Loss: {gen_loss:.4f}, Disc Loss: {disc_loss:.4f}")

        generate_and_save_images(generator, epoch + 1, test_input_batch)

        if (epoch + 1) % 5 == 0:
            save_path = manager.save()
            print(f"Saved checkpoint for epoch {epoch+1} at {save_path}")

        print(f"Epoch {epoch+1} finished. Time taken: {time.time() - epoch_start_time:.2f} sec")
        print(f"  Avg Gen Loss: {g_loss_total/step:.4f}, Avg Disc Loss: {d_loss_total/step:.4f}")
    
    print(f"\n--- Training Complete ---")
    print(f"Total time taken: {(time.time() - start_time) / 3600:.2f} hours")

if __name__ == '__main__':
    train_dataset = create_dataset("./data/rendered_texts/", "./data/iam/lines/")
    fit(train_dataset, EPOCHS)