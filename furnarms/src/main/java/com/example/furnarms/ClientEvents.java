package com.example.furnarms;

import com.example.furnarms.item.ItemGun;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.item.ItemStack;
import net.minecraftforge.client.event.FOVUpdateEvent;
import net.minecraftforge.client.event.InputUpdateEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.common.eventhandler.SubscribeEvent;
import net.minecraftforge.fml.relauncher.Side;

@Mod.EventBusSubscriber(modid = FurnArms.MODID, value = Side.CLIENT)
public class ClientEvents {

    /** Убираем замедление при зажатой ПКМ (иначе автоогонь = ходьба в 5 раз медленнее). */
    @SubscribeEvent
    public static void onInput(InputUpdateEvent e) {
        EntityPlayer p = e.getEntityPlayer();
        if (p.isHandActive() && p.getActiveItemStack().getItem() instanceof ItemGun) {
            e.getMovementInput().moveStrafe *= 5.0F;
            e.getMovementInput().moveForward *= 5.0F;
        }
    }

    /** Зум снайперки при зажатом Shift. */
    @SubscribeEvent
    public static void onFov(FOVUpdateEvent e) {
        EntityPlayer p = e.getEntity();
        ItemStack s = p.getHeldItemMainhand();
        if (s.getItem() instanceof ItemGun && ((ItemGun) s.getItem()).isScoped() && p.isSneaking()) {
            e.setNewfov(e.getNewfov() * 0.2F);
        }
    }
}
