package gtir;

import net.minecraft.nbt.NBTTagCompound;

/**
 * Counters shared by field and storage jobs. Bounds are independent of live config
 * so reducing a tank setting cannot silently truncate previously stored material.
 */
class JobState {

    int stock, cursor, action, channel;

    void writeCounters(NBTTagCompound tag) {
        tag.setInteger("stock", stock);
        tag.setInteger("cursor", cursor);
        tag.setInteger("action", action);
        tag.setInteger("channel", channel);
    }

    void loadCounters(NBTTagCompound tag, boolean hasSample) {
        stock = hasSample ? Bounds.clamp(tag.getInteger("stock"), 0, 320000000) : 0;
        cursor = Bounds.clamp(tag.getInteger("cursor"), 0, 65536);
        int job = tag.getInteger("action");
        action = job < 0 || job > 4 ? 0 : job;
        channel = Bounds.clamp(tag.getInteger("channel"), 0, 3);
    }
}
