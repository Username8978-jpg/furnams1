package com.example.furnarms.item;

import com.example.furnarms.FurnArms;
import net.minecraft.item.ItemAxe;

public class ItemBattleAxe extends ItemAxe {
    public ItemBattleAxe() {
        super(ModItems.STEEL, 9.0F, -3.0F);
        setRegistryName(FurnArms.MODID, "battle_axe");
        setUnlocalizedName(FurnArms.MODID + ".battle_axe");
        setCreativeTab(FurnArms.TAB);
    }
}
