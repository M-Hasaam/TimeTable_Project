import mongoose from "mongoose";

const ConfigSchema = new mongoose.Schema({
  semester: { type: String, required: true },
  lastUpdated: { type: Date, default: Date.now },
  timetableJson: { type: Object, default: {} }
});

export default mongoose.models.Config || mongoose.model("Config", ConfigSchema);
