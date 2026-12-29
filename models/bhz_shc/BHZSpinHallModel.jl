module BHZSpinHallModel

using LinearAlgebra
using WannierNLQG

const A_ANGSTROM = 4.0
const LZ_ANGSTROM = 10.0
const LATTICE = Matrix{Float64}(Diagonal([A_ANGSTROM, A_ANGSTROM, LZ_ANGSTROM]))
const R_TUPLES = ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))
const R_VECTORS = reduce(hcat, collect.(R_TUPLES))
const ZERO_CENTERS = zeros(Float64, 3, 4)
const MAGNETIC_CENTERS = Float64[
    0.0 0.0 0.0 0.0
    0.6 0.6 0.6 0.6
    0.0 0.0 0.0 0.0
]

const TAU_0 = ComplexF64[1 0; 0 1]
const TAU_X = ComplexF64[0 1; 1 0]
const TAU_Y = ComplexF64[0 -im; im 0]
const TAU_Z = ComplexF64[1 0; 0 -1]
const SIG_0 = ComplexF64[1 0; 0 1]
const SIG_X = ComplexF64[0 1; 1 0]
const SIG_Y = ComplexF64[0 -im; im 0]
const SIG_Z = ComplexF64[1 0; 0 -1]

const EXTERNAL_SHR_COUPLING = 0.22

const CASES = (
    (name = "qsh", mass = 1.0, rashba = 0.0, zeeman_z = 0.0, tilt_x = 0.0, centers = ZERO_CENTERS, six_op = false, ext_shr = 0.0),
    (name = "trivial", mass = 2.5, rashba = 0.0, zeeman_z = 0.0, tilt_x = 0.0, centers = ZERO_CENTERS, six_op = false, ext_shr = 0.0),
    (name = "rashba", mass = 1.0, rashba = 0.4, zeeman_z = 0.0, tilt_x = 0.0, centers = ZERO_CENTERS, six_op = false, ext_shr = 0.0),
    (name = "magnetic", mass = 1.1, rashba = 0.4, zeeman_z = 0.35, tilt_x = 0.2, centers = MAGNETIC_CENTERS, six_op = false, ext_shr = 0.0),
    (name = "magnetic_6op_closed", mass = 1.1, rashba = 0.4, zeeman_z = 0.35, tilt_x = 0.2, centers = MAGNETIC_CENTERS, six_op = true, ext_shr = 0.0),
    (name = "magnetic_6op", mass = 1.1, rashba = 0.4, zeeman_z = 0.35, tilt_x = 0.2, centers = MAGNETIC_CENTERS, six_op = true, ext_shr = EXTERNAL_SHR_COUPLING),
)

"""Build real-space hopping blocks H(R) for the 4-band 2D BHZ spin Hall model."""
function hoppings(; mass::Float64, rashba::Float64 = 0.0, zeeman_z::Float64 = 0.0, tilt_x::Float64 = 0.0)
    nr = length(R_TUPLES)
    h_r = zeros(ComplexF64, 4, 4, nr)
    h_r[:, :, 1] .= -mass .* kron(SIG_0, TAU_Z) .+ zeeman_z .* kron(SIG_Z, TAU_0)
    # R = (+1, 0, 0): cos(kx a) = 0.5(e^{+ikx a} + e^{-ikx a}), sin(kx a) = -0.5i e^{+ikx a} + 0.5i e^{-ikx a}
    h_r[:, :, 2] .=
        0.5 .* kron(SIG_0, TAU_Z) .+
        (-0.5im) .* kron(SIG_Z, TAU_X) .+
        (0.5im * rashba) .* kron(SIG_Y, TAU_X) .+
        (0.5 * tilt_x) .* kron(SIG_0, TAU_0)
    h_r[:, :, 3] .= h_r[:, :, 2]'
    # R = (0, +1, 0)
    h_r[:, :, 4] .=
        0.5 .* kron(SIG_0, TAU_Z) .+
        (-0.5im) .* kron(SIG_0, TAU_Y) .+
        (-0.5im * rashba) .* kron(SIG_X, TAU_X)
    h_r[:, :, 5] .= h_r[:, :, 4]'
    return h_r
end

"""Constant onsite Pauli spin matrices in the (s_up, p_up, s_dn, p_dn) basis."""
function onsite_spin()
    s = zeros(ComplexF64, 4, 4, 3)
    s[:, :, 1] .= kron(SIG_X, TAU_0)
    s[:, :, 2] .= kron(SIG_Y, TAU_0)
    s[:, :, 3] .= kron(SIG_Z, TAU_0)
    return s
end

"""Construct explicit six-operator real-space arrays (spin, SH, Sr, SHr) with optional M_x*T-covariant external-band term."""
function six_operator_arrays(h_r::Array{ComplexF64, 3}, centers::Matrix{Float64}, ext_shr::Float64)
    nr = size(h_r, 3)
    s0 = onsite_spin()
    spin_r = zeros(ComplexF64, 4, 4, 3, nr)
    spin_r[:, :, :, 1] .= s0
    sh_r = zeros(ComplexF64, 4, 4, 3, nr)
    sr_r = zeros(ComplexF64, 4, 4, 3, 3, nr)
    shr_r = zeros(ComplexF64, 4, 4, 3, 3, nr)
    for r in 1:nr, s in 1:3
        sh_r[:, :, s, r] .= s0[:, :, s] * h_r[:, :, r]
    end
    for r in 1:nr, s in 1:3, p in 1:3, col in 1:4, row in 1:4
        sr_r[row, col, p, s, r] = spin_r[row, col, s, r] * centers[p, col]
        shr_r[row, col, p, s, r] = sh_r[row, col, s, r] * centers[p, col]
    end
    if ext_shr != 0.0
        # M_x*T-covariant real anti-Hermitian correction to (pos=y, spin=z) at R=0,
        # which survives Hermitianization of -i * SHr and models external-band sHu/sIu coupling.
        anti_tau = ComplexF64[0 1; -1 0]
        shr_r[:, :, 2, 3, 1] .+= ext_shr .* kron(SIG_0, anti_tau)
    end
    return (; spin_r, spin_hamiltonian_r = sh_r, spin_position_r = sr_r, spin_hamiltonian_position_r = shr_r)
end

"""Construct a RealSpaceTBInput for a named Chapter 18 model variant."""
function real_space_input(name::AbstractString)
    spec = only(filter(c -> c.name == name, CASES))
    h_r = hoppings(; mass = spec.mass, rashba = spec.rashba, zeeman_z = spec.zeeman_z, tilt_x = spec.tilt_x)
    base = RealSpaceTBInput(
        lattice = LATTICE,
        r_vectors = R_VECTORS,
        hamiltonian_r = h_r,
        orbital_positions = copy(spec.centers),
        position_model = :point_orbitals,
        wannier_center_convention = "Convention_II",
        operators = (; spin = onsite_spin()),
        source_file = "",
    )
    if !spec.six_op
        return base
    end
    ops6 = six_operator_arrays(h_r, spec.centers, spec.ext_shr)
    return RealSpaceTBInput(
        base.model,
        ops6,
        NamedTuple(),
        "",
        :point_orbitals,
        "Convention_II",
        3,
    )
end

"""Antiunitary magnetic point-group operations {E, M_x * T} preserving the magnetic BHZ variants."""
function magnetic_mxt_operations()
    r_id = Matrix{Int}(I, 3, 3)
    r_mx = Matrix{Int}(Diagonal([-1, 1, 1]))
    d_id = Matrix{ComplexF64}(I, 4, 4)
    d_mxt = kron(SIG_Z, TAU_0)
    return [
        PointOrbitalSymmetryOperation(;
            rotation_fractional = r_id,
            translation_fractional = zeros(Float64, 3),
            representation = d_id,
            antiunitary = false,
        ),
        PointOrbitalSymmetryOperation(;
            rotation_fractional = r_mx,
            translation_fractional = zeros(Float64, 3),
            representation = d_mxt,
            antiunitary = true,
        ),
    ]
end

"""Closed-form 4x4 Bloch Hamiltonian H(k) for plotting band structures along high-symmetry paths."""
function bloch_hamiltonian(k_frac::AbstractVector{<:Real}; mass::Float64, rashba::Float64 = 0.0, zeeman_z::Float64 = 0.0, tilt_x::Float64 = 0.0)
    kx = 2pi * k_frac[1]
    ky = 2pi * k_frac[2]
    return sin(kx) .* kron(SIG_Z, TAU_X) .+
           sin(ky) .* kron(SIG_0, TAU_Y) .+
           (cos(kx) + cos(ky) - mass) .* kron(SIG_0, TAU_Z) .+
           rashba .* (sin(ky) .* kron(SIG_X, TAU_X) .- sin(kx) .* kron(SIG_Y, TAU_X)) .+
           zeeman_z .* kron(SIG_Z, TAU_0) .+
           (tilt_x * cos(kx)) .* kron(SIG_0, TAU_0)
end

end
