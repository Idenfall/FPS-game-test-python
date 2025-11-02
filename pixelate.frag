// pixelate.frag
#version 150

uniform sampler2D tex0;
uniform vec2 screen_size;
uniform float pixel_size;

in vec2 uv;
out vec4 fragColor;

void main() {
    // Calcule la coordonnée du "gros pixel" dans la texture
    vec2 coord = floor(uv * screen_size / pixel_size) * pixel_size / screen_size;
    fragColor = texture(tex0, coord);
}
