StructuredBuffer<float2> coordinates;
RWStructuredBuffer<float> labels;

[shader("compute")]
[numthreads(64, 1, 1)]
void computeMain(uint3 id : SV_DispatchThreadID, uniform uint count)
{
    if (id.x >= count) return;
    float2 xy = coordinates[id.x];
    labels[id.x] = 100.0 * xy.y + xy.x;
}
