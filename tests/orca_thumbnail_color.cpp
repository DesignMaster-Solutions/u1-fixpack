// Function-level contract for Snapmaker/OrcaSlicer#1325. No OpenGL or fake ColorRGBA.
#include <cmath>
#include <iostream>
#include "subject.cpp"

int main()
{
    using Slic3r::ColorRGBA;
    int failures = 0;
    int checks = 0;
    auto check = [&](const char* name, ColorRGBA actual, ColorRGBA expected) {
        ++checks;
        for (int channel = 0; channel < 4; ++channel) {
            if (!std::isfinite(actual[channel]) || std::abs(actual[channel] - expected[channel]) > 0.000001f) {
                std::cerr << name << " channel " << channel << ": got " << actual[channel]
                          << ", expected " << expected[channel] << '\n';
                ++failures;
            }
        }
    };
    for (bool gcode : {false, true}) {
        for (bool unlit : {false, true}) {
            const float floor = gcode && !unlit ? 0.4f : 0.2f;
            check("black", render({0.f, 0.f, 0.f, 1.f}, gcode, unlit), {floor, floor, floor, 1.f});
            check("dark semi-transparent", render({0.15f, 0.1f, 0.05f, 0.6f}, gcode, unlit),
                  {floor, floor, floor, 0.6f});
            const float grey = gcode && !unlit ? 0.4f : 0.3f;
            check("grey between floors", render({0.3f, 0.3f, 0.3f, 1.f}, gcode, unlit),
                  {grey, grey, grey, 1.f});
            for (int channel = 0; channel < 3; ++channel) {
                ColorRGBA edge{0.01f, 0.02f, 0.03f, 0.7f};
                edge[channel] = floor;
                check("one channel exactly at floor", render(edge, gcode, unlit), edge);
                edge[channel] = 0.9f;
                check("one bright channel", render(edge, gcode, unlit), edge);
            }
            check("transparent", render({0.f, 0.f, 0.f, 0.f}, gcode, unlit), {1.f, 1.f, 1.f, 0.3f});
            check("below alpha threshold", render({0.5f, 0.6f, 0.7f, 0.099f}, gcode, unlit),
                  {1.f, 1.f, 1.f, 0.3f});
            check("at alpha threshold", render({0.f, 0.f, 0.f, 0.1f}, gcode, unlit),
                  {floor, floor, floor, 0.1f});
        }
    }
    check("legacy scene black", adjust_color_for_rendering({0.f, 0.f, 0.f, 1.f}),
          {0.2f, 0.2f, 0.2f, 1.f});
    check("legacy scene grey", adjust_color_for_rendering({0.3f, 0.3f, 0.3f, 0.6f}),
          {0.3f, 0.3f, 0.3f, 0.6f});
    std::cout << checks << " color checks; " << failures << " channel failures\n";
    return failures ? 1 : 0;
}
