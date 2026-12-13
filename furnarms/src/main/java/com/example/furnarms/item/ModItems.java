package com.example.furnarms.item;

import com.example.furnarms.FurnArms;
import net.minecraft.init.SoundEvents;
import net.minecraft.item.Item;
import net.minecraft.item.ItemSword;
import net.minecraftforge.common.util.EnumHelper;

public class ModItems {
    public static final Item.ToolMaterial STEEL =
            EnumHelper.addToolMaterial("FURNARMS_STEEL", 3, 900, 7.0F, 3.0F, 12);

    public static final Item STEEL_SWORD = new ItemSword(STEEL)
            .setRegistryName(FurnArms.MODID, "steel_sword")
            .setUnlocalizedName(FurnArms.MODID + ".steel_sword")
            .setCreativeTab(FurnArms.TAB);

    public static final Item BATTLE_AXE = new ItemBattleAxe();

    // ----- патроны -----
    public static final Item AMMO_556 = ammo("ammo_556");
    public static final Item AMMO_792 = ammo("ammo_792");
    public static final Item AMMO_50AE = ammo("ammo_50ae");

    // ----- огнестрел -----
    //                                   name       dmg  delay mag reload spread range auto  scoped ammo       sound                         vol  pitch
    public static final Item M4A1 = new ItemGun("m4a1",   4.0, 2,  30, 45, 0.02F, 80,  true,  false, AMMO_556,  SoundEvents.ENTITY_ARROW_SHOOT,    1.0F, 1.7F);
    public static final Item KAR98K = new ItemGun("kar98k", 18.0, 28, 5, 70, 0.004F, 200, false, true,  AMMO_792,  SoundEvents.ENTITY_GENERIC_EXPLODE, 0.7F, 1.6F);
    public static final Item DEAGLE = new ItemGun("deagle", 9.0, 10, 7, 40, 0.012F, 60,  false, false, AMMO_50AE, SoundEvents.ENTITY_GENERIC_EXPLODE, 0.5F, 2.0F);

    private static Item ammo(String name) {
        return new Item()
                .setRegistryName(FurnArms.MODID, name)
                .setUnlocalizedName(FurnArms.MODID + "." + name)
                .setCreativeTab(FurnArms.TAB);
    }
}
