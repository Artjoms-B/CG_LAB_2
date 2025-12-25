VERT_SHADER = """
#version 330 core
layout (location=0) in vec3 aPos;
layout (location=1) in vec3 aNormal;
layout (location=2) in vec2 aUV;

uniform mat4 uModel;
uniform mat4 uView;
uniform mat4 uProj;

uniform mat3 uUVTransform;

out vec3 vWorldPos;
out vec3 vNormal;
out vec2 vUV;

void main(){
    vec4 world = uModel * vec4(aPos, 1.0);
    vWorldPos = world.xyz;
    vNormal   = mat3(transpose(inverse(uModel))) * aNormal;

    vec3 tuv = uUVTransform * vec3(aUV, 1.0);
    vUV = tuv.xy;

    gl_Position = uProj * uView * world;
}
"""

FRAG_SHADER = """
#version 330 core
in vec3 vWorldPos;
in vec3 vNormal;
in vec2 vUV;

out vec4 FragColor;

uniform sampler2D uTex;
uniform vec3 uCamPos;

uniform vec3 uDirLightDir;
uniform vec3 uDirLightColor;

uniform vec3 uPointLightPos;
uniform vec3 uPointLightColor;

uniform float uShininess;
uniform int uSelected;

void main(){
    vec3 N = normalize(vNormal);
    vec3 V = normalize(uCamPos - vWorldPos);

    vec3 albedo = texture(uTex, vUV).rgb;
    vec3 ambient = 0.15 * albedo;

    vec3 Ld = normalize(-uDirLightDir);
    float diffD = max(dot(N, Ld), 0.0);
    vec3 R = reflect(-Ld, N);
    float specD = pow(max(dot(V, R), 0.0), uShininess);
    vec3 dir = (diffD * albedo + 0.35 * specD) * uDirLightColor;

    vec3 Lp = uPointLightPos - vWorldPos;
    float dist = length(Lp);
    vec3 Lpn = normalize(Lp);
    float att = 1.0 / (1.0 + 0.12*dist + 0.04*dist*dist);

    float diffP = max(dot(N, Lpn), 0.0);
    vec3 Rp = reflect(-Lpn, N);
    float specP = pow(max(dot(V, Rp), 0.0), uShininess);
    vec3 point = att * (diffP * albedo + 0.45 * specP) * uPointLightColor;

    vec3 color = ambient + dir + point;

    if (uSelected == 1) {
        // subtle highlight
        color = color * 1.25 + vec3(0.15, 0.2, 0.35);
    }
    
    FragColor = vec4(color, 1.0);
    }
"""
