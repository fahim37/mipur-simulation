// Boats on Hatirjheel: where they lie, where the lake is open, the way of the mission and of the time run. The jetties, bridges and the stage come from the map (hatir_data.js).
import { JETS, JETTY, STAGE } from '../world/hatir_data.js';
/** A jetty: x z of its outer end, yaw (+z to the land), l: metres long. The boat lies on its +x side, which stays free, bow outwards. */
export const JET = {}; JETS.forEach(([n], i) => { const [x, z, yaw, y, w] = JETTY[i]; JET[n] = { n, x, z, yaw, y, w }; });
/** A point in the space of a jetty: a to the free side, b towards the land. */
export const jet = (j, a, b, o = {}) => { const s = Math.sin(j.yaw), c = Math.cos(j.yaw); o.x = j.x + a * c + b * s; o.z = j.z - a * s + b * c; return o; };
export const BERTH = { a: 2.65, b: 4.6 }; export const HOME = ['plaza', 'west', 'modhubag', 'fdc', 'begun', 'rampura'];
/** The stage of the show: he comes alongside from the open water in the east. */
export const SHOW = { x: STAGE[0], z: STAGE[1], r: STAGE[2] };
export const START = JET.plaza, SOUTH = JET.modhubag, WEST = JET.west;
/** x, z; the gates of the first quiet part, from the jetty through the big water under the middle bridge into the west pond. */
export const GATES = [[4798, 3915], [4745, 3985], [4688, 4060], [4640, 4150], [4588, 4243], [4538, 4299], [4470, 4366], [4418, 4408]];
export const FLOAT1 = [4368, 4432];
/** From the west pond south to the jetty where the last parcel stands. */
export const DOWN = [[4385, 4480], [4388, 4530], [4376, 4584], [4357, 4634], [4340, 4664], [4336, 4705], [4318, 4748], [4296, 4794], [4258, 4856], [4212, 4930], [4170, 4998], [4150, 5056], [4144, 5106], [4158, 5160], [4180, 5220]];
/** The other one flees the same way back and then round and round on the big water. */
export const FLEE = [[4176, 5215], [4156, 5160], [4143, 5107], [4148, 5060], [4168, 4998], [4210, 4932], [4256, 4858], [4294, 4796], [4316, 4750], [4334, 4706], [4340, 4664], [4358, 4632], [4378, 4582], [4390, 4530], [4392, 4480], [4418, 4420], [4465, 4371], [4509, 4324], [4552, 4286], [4600, 4236], [4640, 4170], [4655, 4095], [4700, 4040], [4760, 4080], [4780, 4140], [4720, 4180], [4660, 4180]]; export const LOOP = 20 /* from this point it goes round */;
/** Where the police launch waits: near the middle bridge and in the big water. */
export const LAUNCH = [[4720, 4130], [4560, 4278], [4395, 4470], [4310, 4395], [4340, 4690], [4262, 4850], [4165, 5005]];
/** The time run: from the plaza jetty over the big water, under the bridge, round the west pond and home again. */
export const RUN = [[4798, 3915], [4745, 3985], [4668, 4040], [4640, 4145], [4588, 4243], [4538, 4297], [4466, 4369], [4398, 4425], [4310, 4400], [4262, 4345], [4330, 4322], [4405, 4352], [4468, 4366], [4540, 4294], [4622, 4226], [4715, 4180], [4795, 4110], [4812, 4015], [4798, 3920]];
/** Seconds for the three prizes, and the taka. */
export const PRIZE = [[128, 900], [145, 650], [170, 400], [1e9, 200]];
/** Checkpoint on the way home: his boat floats in the west pond, near the west jetty. */
export const POND = { x: 4205, z: 4338, yaw: -1.57 };
